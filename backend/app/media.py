from __future__ import annotations

import asyncio
import shutil
import sys
import wave
from pathlib import Path
from typing import AsyncIterator, Callable, Awaitable, Optional


def ffmpeg_install_instructions() -> str:
    if sys.platform.startswith("darwin"):
        return "Install ffmpeg: `brew install ffmpeg` (Homebrew)"
    if sys.platform.startswith("win"):
        return (
            "Install ffmpeg: Download from ffmpeg.org and extract to project root folder "
            "(e.g., ffmpeg-xxx/bin/ffmpeg.exe), or install via `choco install ffmpeg`"
        )
    return "Install ffmpeg: `sudo apt-get install ffmpeg` (Debian/Ubuntu) or your distro package manager"


def find_ffmpeg(bin_name: str = "ffmpeg") -> str | None:
    """
    Find ffmpeg binary.
    
    Args:
        bin_name: Either 'ffmpeg' to search in PATH, or a full path to ffmpeg binary.
    
    Returns:
        Path to ffmpeg if found, None otherwise.
    """
    # If bin_name is a full path, check if it exists
    if bin_name and bin_name != "ffmpeg":
        path = Path(bin_name)
        if path.is_file():
            return str(path)
    
    # Search in system PATH
    return shutil.which(bin_name)


async def normalize_to_wav_mono_16k(
    *,
    ffmpeg_bin: str,
    input_path: Path,
    output_wav_path: Path,
    on_log: Optional[Callable[[str], Awaitable[None]]] = None,
) -> str:
    output_wav_path.parent.mkdir(parents=True, exist_ok=True)

    cmd = [
        ffmpeg_bin,
        "-y",
        "-progress", "pipe:1",  # Output progress to stdout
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

    log_lines: list[str] = []
    
    # Read stderr in real-time (ffmpeg outputs progress info here)
    async def read_stream(stream: asyncio.StreamReader, prefix: str) -> None:
        while True:
            try:
                line = await asyncio.wait_for(stream.readline(), timeout=60.0)
            except asyncio.TimeoutError:
                break
            if not line:
                break
            text = line.decode("utf-8", errors="replace").rstrip()
            if text:
                log_lines.append(f"[{prefix}] {text}")
                if on_log:
                    # Filter and format important ffmpeg messages
                    if any(k in text.lower() for k in ["duration", "time=", "speed=", "size=", "stream", "error", "warning"]):
                        try:
                            await on_log(text)
                        except Exception:
                            pass  # Don't let log failures stop processing

    # Read stdout for progress
    async def read_progress(stream: asyncio.StreamReader) -> None:
        while True:
            try:
                line = await asyncio.wait_for(stream.readline(), timeout=60.0)
            except asyncio.TimeoutError:
                break
            if not line:
                break
            text = line.decode("utf-8", errors="replace").rstrip()
            if text and on_log:
                # Parse progress output
                if text.startswith("out_time=") or text.startswith("speed="):
                    try:
                        await on_log(text)
                    except Exception:
                        pass

    # Run both readers concurrently
    if proc.stdout and proc.stderr:
        await asyncio.gather(
            read_progress(proc.stdout),
            read_stream(proc.stderr, "ffmpeg"),
        )
    
    await proc.wait()

    combined = "\n".join(log_lines[-20:]) if log_lines else ""  # Keep last 20 lines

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

