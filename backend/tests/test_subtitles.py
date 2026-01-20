from pathlib import Path

import pysubs2

from backend.app.stt import Segment
from backend.app.subtitles import write_srt


def test_write_srt_creates_valid_srt(tmp_path: Path) -> None:
    out = tmp_path / "out.srt"
    segments = [
        Segment(start=0.0, end=1.2, text="Hello"),
        Segment(start=1.2, end=2.5, text="World"),
    ]

    write_srt(segments=segments, output_path=out)
    assert out.exists()

    subs = pysubs2.load(str(out), encoding="utf-8")
    assert len(subs.events) == 2
    assert subs.events[0].start < subs.events[0].end
    assert subs.events[1].start < subs.events[1].end
    assert subs.events[0].start <= subs.events[1].start

