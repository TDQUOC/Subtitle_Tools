from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Optional

import aiofiles

from .config import settings
from .media import ffmpeg_install_instructions, find_ffmpeg, normalize_to_wav_mono_16k, wav_duration_seconds
from .models import Job, JobStatus, JobStep, JobWsMessage
from .storage import job_storage
from .stt import Segment, transcribe_with_progress
from .subtitles import write_srt
from .translate import translate_segments_with_progress
from .ws import ws_manager


async def save_and_publish(job: Job, message: str, log: str | None = None) -> None:
    job.touch()
    await job_storage.upsert(job)
    ws_msg = JobWsMessage(
        job_id=job.id,
        status=job.status,
        step=job.step,
        progress=job.progress,
        message=message,
        log=log,
    )
    await ws_manager.broadcast(job.id, ws_msg.model_dump(mode="json"))


async def _append_job_log(job_id: str, line: str) -> None:
    settings.logs_dir.mkdir(parents=True, exist_ok=True)
    log_path = settings.logs_dir / f"{job_id}.log"
    async with aiofiles.open(log_path, "a", encoding="utf-8") as f:
        await f.write(line.rstrip() + "\n")


async def _broadcast_log(job: Job, log_line: str) -> None:
    """Broadcast a log line to WebSocket clients without saving to storage."""
    ws_msg = JobWsMessage(
        job_id=job.id,
        status=job.status,
        step=job.step,
        progress=job.progress,
        message="",
        log=log_line,
    )
    await ws_manager.broadcast(job.id, ws_msg.model_dump(mode="json"))


_stt_semaphore = asyncio.Semaphore(settings.stt_max_concurrent)
_job_tasks: dict[str, asyncio.Task[None]] = {}
_job_tasks_lock = asyncio.Lock()


def _progress_clamp(v: int) -> int:
    return max(0, min(100, v))


async def start_job(job_id: str) -> None:
    async with _job_tasks_lock:
        existing = _job_tasks.get(job_id)
        if existing and not existing.done():
            return
        task = asyncio.create_task(_run_job(job_id), name=f"job:{job_id}")
        _job_tasks[job_id] = task


async def _run_job(job_id: str) -> None:
    job = await job_storage.get(job_id)
    if not job:
        return

    try:
        await _append_job_log(job_id, f"[start] job_id={job_id}")

        ffmpeg_path = find_ffmpeg(settings.ffmpeg_bin)
        if not ffmpeg_path:
            raise RuntimeError(f"`ffmpeg` not found in PATH. {ffmpeg_install_instructions()}")

        if not job.input_path:
            raise RuntimeError("job.input_path is missing")

        input_path = Path(job.input_path)
        if not input_path.exists():
            raise RuntimeError("uploaded file not found on disk")

        job.status = JobStatus.running
        job.step = JobStep.extract_audio
        job.progress = 10
        await save_and_publish(job, "normalizing audio")

        normalized_path = Path(settings.uploads_dir) / job_id / "normalized.wav"
        
        async def on_ffmpeg_log(line: str) -> None:
            await _broadcast_log(job, f"[ffmpeg] {line}")
            await _append_job_log(job_id, f"[ffmpeg] {line}")
        
        ffmpeg_log = await normalize_to_wav_mono_16k(
            ffmpeg_bin=ffmpeg_path,
            input_path=input_path,
            output_wav_path=normalized_path,
            on_log=on_ffmpeg_log,
        )
        await _append_job_log(job_id, "[ffmpeg] ok")
        if ffmpeg_log:
            await _append_job_log(job_id, ffmpeg_log)

        job.normalized_audio_path = str(normalized_path)
        job.step = JobStep.stt
        job.progress = 20
        await save_and_publish(job, "transcribing")

        total_seconds = wav_duration_seconds(normalized_path)
        if total_seconds <= 0:
            total_seconds = 1.0

        async def on_progress(processed_end_sec: float) -> None:
            ratio = min(max(processed_end_sec / total_seconds, 0.0), 1.0)
            job.progress = _progress_clamp(20 + int(round(60 * ratio)))
            await save_and_publish(job, "transcribing")

        async def on_stt_log(line: str) -> None:
            await _broadcast_log(job, f"[whisper] {line}")
            await _append_job_log(job_id, f"[whisper] {line}")

        async with _stt_semaphore:
            segments, detected_language = await transcribe_with_progress(
                audio_path=str(normalized_path),
                model_size=job.params.model_size,
                device=job.params.device,
                compute_type=job.params.compute_type,
                language=job.params.language_code if job.params.language_mode == "manual" else None,
                on_progress=on_progress,
                on_log=on_stt_log,
            )

        await _append_job_log(job_id, f"[stt] detected_language={detected_language} segments={len(segments)}")

        if job.params.translate:
            source_lang = job.params.language_code if job.params.language_mode == "manual" else detected_language
            if not source_lang:
                raise RuntimeError("unable to determine source language for translation")
            if not job.params.target_language_code:
                raise RuntimeError("target_language_code is missing")

            job.step = JobStep.translate
            job.progress = 80
            await save_and_publish(job, "translating")

            async def on_translate(i: int, total: int) -> None:
                ratio = (i / total) if total else 1.0
                job.progress = _progress_clamp(80 + int(round(10 * ratio)))
                await save_and_publish(job, "translating")

            async def on_translate_log(line: str) -> None:
                await _broadcast_log(job, f"[argos] {line}")
                await _append_job_log(job_id, f"[argos] {line}")

            segments = await translate_segments_with_progress(
                segments=segments,
                from_code=source_lang,
                to_code=job.params.target_language_code,
                on_progress=on_translate,
                on_log=on_translate_log,
            )
            await _append_job_log(job_id, "[translate] ok")

        job.step = JobStep.write_srt
        job.progress = 90
        await save_and_publish(job, "writing srt")

        output_path = settings.outputs_dir / f"{job_id}.srt"
        write_srt(segments=segments, output_path=output_path, offset_ms=job.params.offset_ms)
        job.output_srt_path = str(output_path)

        job.step = JobStep.done
        job.status = JobStatus.succeeded
        job.progress = 100
        await save_and_publish(job, "done")
        await _append_job_log(job_id, "[done] succeeded")
    except Exception as e:
        job.status = JobStatus.failed
        job.step = JobStep.done
        job.progress = _progress_clamp(job.progress)
        job.error_message = str(e)
        await save_and_publish(job, f"failed: {e}")
        await _append_job_log(job_id, f"[error] {e}")
