from __future__ import annotations

from pathlib import Path
from typing import Iterable, Optional

import pysubs2

from .stt import Segment


def write_srt(
    *,
    segments: Iterable[Segment],
    output_path: Path,
    offset_ms: int = 0,
    encoding: str = "utf-8",
) -> None:
    subs = pysubs2.SSAFile()

    for seg in segments:
        start_ms = int(round(seg.start * 1000.0)) + offset_ms
        end_ms = int(round(seg.end * 1000.0)) + offset_ms
        start_ms = max(0, start_ms)
        end_ms = max(0, end_ms)
        if end_ms <= start_ms:
            continue
        subs.events.append(pysubs2.SSAEvent(start=start_ms, end=end_ms, text=seg.text))

    output_path.parent.mkdir(parents=True, exist_ok=True)
    subs.save(str(output_path), encoding=encoding)

