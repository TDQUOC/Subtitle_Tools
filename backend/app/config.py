from __future__ import annotations

import os
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import List


def _project_root() -> Path:
    return Path(__file__).resolve().parents[2]


def _find_local_ffmpeg() -> str:
    """Find ffmpeg binary in project root (for Windows portable version)."""
    root = _project_root()
    
    # Platform-specific patterns
    if sys.platform.startswith("win"):
        # Windows: look for .exe files
        search_patterns = [
            "ffmpeg*/bin/ffmpeg.exe",
            "ffmpeg*/ffmpeg.exe",
            "ffmpeg.exe",
        ]
    else:
        # macOS/Linux: look for non-.exe files first, then .exe as fallback
        search_patterns = [
            "ffmpeg*/bin/ffmpeg",
            "ffmpeg",
        ]
    
    for pattern in search_patterns:
        matches = list(root.glob(pattern))
        if matches:
            ffmpeg_path = matches[0]
            if ffmpeg_path.is_file():
                return str(ffmpeg_path)
    
    return ""


def _get_ffmpeg_bin() -> str:
    """Get ffmpeg binary path with priority: ENV > local > system PATH."""
    # 1. Check environment variable
    env_ffmpeg = os.getenv("FFMPEG_BIN", "")
    if env_ffmpeg:
        return env_ffmpeg
    
    # 2. Check for local ffmpeg in project (especially for Windows)
    local_ffmpeg = _find_local_ffmpeg()
    if local_ffmpeg:
        return local_ffmpeg
    
    # 3. Fall back to system PATH
    return "ffmpeg"


@dataclass(frozen=True)
class Settings:
    project_root: Path = _project_root()
    data_dir: Path = project_root / "data"
    uploads_dir: Path = data_dir / "uploads"
    outputs_dir: Path = data_dir / "outputs"
    logs_dir: Path = data_dir / "logs"
    jobs_path: Path = data_dir / "jobs.json"

    # Models directories
    models_dir: Path = project_root / "models"
    whisper_models_dir: Path = models_dir / "whisper"
    argos_models_dir: Path = models_dir / "argos-translate"

    ffmpeg_bin: str = _get_ffmpeg_bin()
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
    settings.whisper_models_dir.mkdir(parents=True, exist_ok=True)
    settings.argos_models_dir.mkdir(parents=True, exist_ok=True)
