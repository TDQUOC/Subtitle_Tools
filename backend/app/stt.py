from __future__ import annotations

import asyncio
import threading
from dataclasses import dataclass
from typing import Awaitable, Callable, List, Optional, Tuple

from faster_whisper import WhisperModel

from .config import settings


@dataclass(frozen=True)
class Segment:
    start: float
    end: float
    text: str


_MODEL_LOCK = threading.Lock()
_MODEL_CACHE: dict[tuple[str, str, str], WhisperModel] = {}


def get_model(model_size: str, device: str, compute_type: str) -> WhisperModel:
    key = (model_size, device, compute_type)
    with _MODEL_LOCK:
        model = _MODEL_CACHE.get(key)
        if model is None:
            # Use local models directory for downloading/caching whisper models
            download_root = str(settings.whisper_models_dir)
            model = WhisperModel(
                model_size,
                device=device,
                compute_type=compute_type,
                download_root=download_root,
            )
            _MODEL_CACHE[key] = model
        return model


def _transcribe_sync(
    *,
    audio_path: str,
    model_size: str,
    device: str,
    compute_type: str,
    language: Optional[str],
    on_segment_end: Callable[[float], None],
    on_log: Optional[Callable[[str], None]] = None,
) -> Tuple[List[Segment], str]:
    if on_log:
        on_log(f"Loading model: {model_size} (device={device}, compute_type={compute_type})")
    
    model = get_model(model_size=model_size, device=device, compute_type=compute_type)
    
    if on_log:
        on_log(f"Starting transcription of: {audio_path}")
    
    segments_iter, info = model.transcribe(
        audio_path,
        beam_size=5,
        language=language,
        vad_filter=False,
    )

    detected_language = getattr(info, "language", None) or (language or "")
    if on_log:
        on_log(f"Detected language: {detected_language}")

    segments: List[Segment] = []
    for seg in segments_iter:
        text = (getattr(seg, "text", "") or "").strip()
        start = float(getattr(seg, "start", 0.0) or 0.0)
        end = float(getattr(seg, "end", 0.0) or 0.0)
        segments.append(Segment(start=start, end=end, text=text))
        on_segment_end(end)
        if on_log and text:
            on_log(f"[{start:.2f}s - {end:.2f}s] {text[:80]}{'...' if len(text) > 80 else ''}")

    if on_log:
        on_log(f"Transcription complete: {len(segments)} segments")
    
    return segments, str(detected_language)


async def transcribe_with_progress(
    *,
    audio_path: str,
    model_size: str,
    device: str,
    compute_type: str,
    language: Optional[str],
    on_progress: Callable[[float], Awaitable[None]],
    on_log: Optional[Callable[[str], Awaitable[None]]] = None,
) -> Tuple[List[Segment], str]:
    loop = asyncio.get_running_loop()

    def _on_segment_end(end_sec: float) -> None:
        asyncio.run_coroutine_threadsafe(on_progress(end_sec), loop)
    
    def _on_log_sync(msg: str) -> None:
        if on_log:
            asyncio.run_coroutine_threadsafe(on_log(msg), loop)

    return await asyncio.to_thread(
        _transcribe_sync,
        audio_path=audio_path,
        model_size=model_size,
        device=device,
        compute_type=compute_type,
        language=language,
        on_segment_end=_on_segment_end,
        on_log=_on_log_sync,
    )

