from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import List


def _project_root() -> Path:
    return Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class Settings:
    project_root: Path = _project_root()
    data_dir: Path = project_root / "data"
    uploads_dir: Path = data_dir / "uploads"
    outputs_dir: Path = data_dir / "outputs"
    logs_dir: Path = data_dir / "logs"
    jobs_path: Path = data_dir / "jobs.json"

    ffmpeg_bin: str = os.getenv("FFMPEG_BIN", "ffmpeg")
    stt_max_concurrent: int = int(os.getenv("STT_MAX_CONCURRENT", "1"))

    cors_origins: List[str] = None  # type: ignore[assignment]

    def __post_init__(self) -> None:
        origins = os.getenv("CORS_ORIGINS", "http://localhost:5173")
        object.__setattr__(self, "cors_origins", [o.strip() for o in origins.split(",") if o.strip()])


settings = Settings()


def ensure_data_dirs() -> None:
    settings.uploads_dir.mkdir(parents=True, exist_ok=True)
    settings.outputs_dir.mkdir(parents=True, exist_ok=True)
    settings.logs_dir.mkdir(parents=True, exist_ok=True)
