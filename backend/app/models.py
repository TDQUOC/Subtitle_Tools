from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, Literal, Optional

from pydantic import BaseModel, Field


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class JobStatus(str, Enum):
    queued = "queued"
    running = "running"
    succeeded = "succeeded"
    failed = "failed"


class JobStep(str, Enum):
    upload = "upload"
    extract_audio = "extract_audio"
    stt = "stt"
    translate = "translate"
    write_srt = "write_srt"
    done = "done"


ModelSize = Literal["tiny", "base", "small", "medium", "large-v3"]
DeviceType = Literal["cpu", "cuda"]
ComputeType = Literal["int8", "int8_float16", "float16", "float32"]
LanguageMode = Literal["auto", "manual"]


class JobParams(BaseModel):
    language_mode: LanguageMode = "auto"
    language_code: Optional[str] = None
    translate: bool = False
    target_language_code: Optional[str] = None
    model_size: ModelSize = "small"
    device: DeviceType = "cpu"
    compute_type: ComputeType = "int8"
    offset_ms: int = 0


class Job(BaseModel):
    id: str
    status: JobStatus = JobStatus.queued
    progress: int = 0
    step: JobStep = JobStep.upload
    created_at: datetime = Field(default_factory=utcnow)
    updated_at: datetime = Field(default_factory=utcnow)

    input_filename: Optional[str] = None
    input_path: Optional[str] = None
    normalized_audio_path: Optional[str] = None
    output_srt_path: Optional[str] = None

    params: JobParams
    error_message: Optional[str] = None

    def touch(self) -> None:
        self.updated_at = utcnow()

    def to_public_dict(self) -> Dict[str, Any]:
        return self.model_dump(mode="json")


class JobWsMessage(BaseModel):
    job_id: str
    status: JobStatus
    step: JobStep
    progress: int
    message: str
    log: Optional[str] = None  # Single log line for real-time streaming

