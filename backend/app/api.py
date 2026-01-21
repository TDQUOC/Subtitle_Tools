from __future__ import annotations

import uuid
from pathlib import Path
from typing import Any, Dict, List, Optional

import aiofiles
from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse

from .config import settings
from .jobs import save_and_publish, start_job
from .models import ComputeType, DeviceType, Job, JobParams, JobStatus, JobStep, LanguageMode, ModelSize
from .storage import job_storage
from .translate import list_installed_pairs

router = APIRouter()


@router.get("/health")
async def health() -> dict:
    return {"ok": True}


def _safe_filename(name: str) -> str:
    base = Path(name or "").name
    return base.replace("\x00", "") or "upload.bin"


def _default_compute_type(device: DeviceType) -> ComputeType:
    return "int8" if device == "cpu" else "float16"


@router.post("/jobs")
async def create_job(
    file: UploadFile = File(...),
    language_mode: LanguageMode = Form("auto"),
    language_code: Optional[str] = Form(None),
    translate: bool = Form(False),
    target_language_code: Optional[str] = Form(None),
    model_size: ModelSize = Form("small"),
    device: DeviceType = Form("cpu"),
    compute_type: Optional[ComputeType] = Form(None),
) -> Dict[str, Any]:
    if language_mode == "manual" and not language_code:
        raise HTTPException(status_code=400, detail="language_code is required when language_mode=manual")

    if translate and not target_language_code:
        raise HTTPException(status_code=400, detail="target_language_code is required when translate=true")

    job_id = uuid.uuid4().hex
    filename = _safe_filename(file.filename or "")

    job_upload_dir = settings.uploads_dir / job_id
    job_upload_dir.mkdir(parents=True, exist_ok=True)
    input_path = job_upload_dir / filename

    chunk_size = 1024 * 1024
    async with aiofiles.open(input_path, "wb") as out:
        while True:
            chunk = await file.read(chunk_size)
            if not chunk:
                break
            await out.write(chunk)

    await file.close()

    params = JobParams(
        language_mode=language_mode,
        language_code=language_code if language_mode == "manual" else None,
        translate=translate,
        target_language_code=target_language_code if translate else None,
        model_size=model_size,
        device=device,
        compute_type=compute_type or _default_compute_type(device),
    )

    job = Job(
        id=job_id,
        status=JobStatus.queued,
        progress=0,
        step=JobStep.upload,
        input_filename=filename,
        input_path=str(input_path),
        params=params,
    )

    await save_and_publish(job, "uploaded")
    await start_job(job_id)
    return {"job_id": job_id}



@router.get("/jobs/{job_id}")
async def get_job(job_id: str) -> Job:
    job = await job_storage.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="job not found")
    return job


@router.get("/jobs/{job_id}/download")
async def download_srt(job_id: str) -> FileResponse:
    job = await job_storage.get(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="job not found")

    if not job.output_srt_path:
        raise HTTPException(status_code=409, detail="job has no output yet")

    path = Path(job.output_srt_path)
    if not path.exists():
        raise HTTPException(status_code=404, detail="output file missing")

    return FileResponse(
        path,
        media_type="application/x-subrip",
        filename=path.name,
    )


@router.get("/languages")
async def list_stt_languages() -> Dict[str, List[Dict[str, str]]]:
    languages = [
        {"code": "en", "name": "English"},
        {"code": "vi", "name": "Vietnamese"},
        {"code": "ja", "name": "Japanese"},
        {"code": "ko", "name": "Korean"},
        {"code": "zh", "name": "Chinese"},
        {"code": "fr", "name": "French"},
        {"code": "de", "name": "German"},
        {"code": "es", "name": "Spanish"},
        {"code": "it", "name": "Italian"},
        {"code": "pt", "name": "Portuguese"},
        {"code": "ru", "name": "Russian"},
    ]
    return {"languages": languages}


@router.get("/translate/languages")
async def list_translate_languages() -> Dict[str, Any]:
    pairs, message = list_installed_pairs()
    payload: Dict[str, Any] = {"pairs": pairs}
    if message:
        payload["message"] = message
    return payload
