from __future__ import annotations

import asyncio
import shutil
import sys
import wave
from pathlib import Path


def ffmpeg_install_instructions() -> str:
    if sys.platform.startswith("darwin"):
        return "Install ffmpeg: `brew install ffmpeg` (Homebrew)"
    if sys.platform.startswith("win"):
        return "Install ffmpeg: `choco install ffmpeg` (Chocolatey) or download from ffmpeg.org and add to PATH"
    return "Install ffmpeg: `sudo apt-get install ffmpeg` (Debian/Ubuntu) or your distro package manager"


def find_ffmpeg(bin_name: str = "ffmpeg") -> str | None:
    return shutil.which(bin_name)


async def normalize_to_wav_mono_16k(
    *,
    ffmpeg_bin: str,
    input_path: Path,
    output_wav_path: Path,
) -> str:
    output_wav_path.parent.mkdir(parents=True, exist_ok=True)

    cmd = [
        ffmpeg_bin,
        "-y",
        "-i",
        str(input_path),
        "-map",
        "0:a:0",
        "-vn",
        "-ac",
        "1",
        "-ar",
        "16000",
        "-f",
        "wav",
        str(output_wav_path),
    ]

    proc = await asyncio.create_subprocess_exec(
        *cmd,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    stdout_b, stderr_b = await proc.communicate()

    stdout = (stdout_b or b"").decode("utf-8", errors="replace")
    stderr = (stderr_b or b"").decode("utf-8", errors="replace")
    combined = "\n".join([s for s in [stdout.strip(), stderr.strip()] if s])

    if proc.returncode != 0:
        raise RuntimeError(f"ffmpeg failed (code {proc.returncode}).\n{combined}")

    return combined


def wav_duration_seconds(wav_path: Path) -> float:
    with wave.open(str(wav_path), "rb") as wf:
        frames = wf.getnframes()
        rate = wf.getframerate()
        if not rate:
            return 0.0
        return float(frames) / float(rate)

