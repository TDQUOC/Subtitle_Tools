from __future__ import annotations

import asyncio
import os
from typing import Any, Awaitable, Callable, Dict, List, Optional, Tuple

from .config import settings
from .stt import Segment


def _setup_argos_data_dir() -> None:
    """Configure Argos Translate to use local models directory."""
    argos_dir = str(settings.argos_models_dir)
    # Set environment variables before importing argostranslate
    os.environ["ARGOS_TRANSLATE_DATA_DIR"] = argos_dir
    os.environ["XDG_DATA_HOME"] = str(settings.models_dir)


def list_installed_pairs() -> Tuple[List[Dict[str, str]], Optional[str]]:
    try:
        _setup_argos_data_dir()
        import argostranslate.translate  # type: ignore
    except Exception:
        return [], "argostranslate is not installed"

    langs = argostranslate.translate.get_installed_languages()  # type: ignore[attr-defined]
    pairs: List[Dict[str, str]] = []

    for from_lang in langs or []:
        from_code = getattr(from_lang, "code", None)
        if not from_code:
            continue
        from_name = getattr(from_lang, "name", None) or str(from_code)

        # Use translations_from (newer API) or translations (older API)
        translations = getattr(from_lang, "translations_from", None) or getattr(from_lang, "translations", []) or []
        for tr in translations:
            to_lang = getattr(tr, "to_lang", None)
            to_code = getattr(to_lang, "code", None)
            if not to_code or to_code == from_code:  # Skip self-translations
                continue
            to_name = getattr(to_lang, "name", None) or str(to_code)

            pairs.append(
                {
                    "from_code": str(from_code),
                    "from_name": str(from_name),
                    "to_code": str(to_code),
                    "to_name": str(to_name),
                }
            )

    pairs.sort(key=lambda p: (p["from_code"], p["to_code"]))
    if not pairs:
        return [], "no Argos language pairs installed"
    return pairs, None


def _ensure_pair_installed(from_code: str, to_code: str) -> None:
    pairs, _ = list_installed_pairs()
    allowed = {(p["from_code"], p["to_code"]) for p in pairs}
    if (from_code, to_code) not in allowed:
        raise RuntimeError(
            "Requested Argos language pair is not installed "
            f"({from_code} -> {to_code}). Install a local .argosmodel package first."
        )


def _translate_sync(
    *,
    segments: List[Segment],
    from_code: str,
    to_code: str,
    on_index: Callable[[int, int], None],
    on_log: Optional[Callable[[str], None]] = None,
) -> List[Segment]:
    _setup_argos_data_dir()
    import argostranslate.translate  # type: ignore

    if on_log:
        on_log(f"Starting translation: {from_code} -> {to_code}")
        on_log(f"Total segments to translate: {len(segments)}")

    translated: List[Segment] = []
    total = len(segments)
    for i, seg in enumerate(segments, start=1):
        text = seg.text or ""
        out = argostranslate.translate.translate(text, from_code, to_code)  # type: ignore[attr-defined]
        translated.append(Segment(start=seg.start, end=seg.end, text=str(out)))
        on_index(i, total)
        if on_log and i % 10 == 0:  # Log every 10 segments to avoid spam
            on_log(f"Translated {i}/{total} segments")
    
    if on_log:
        on_log(f"Translation complete: {total} segments translated")
    
    return translated


async def translate_segments_with_progress(
    *,
    segments: List[Segment],
    from_code: str,
    to_code: str,
    on_progress: Callable[[int, int], Awaitable[None]],
    on_log: Optional[Callable[[str], Awaitable[None]]] = None,
) -> List[Segment]:
    _ensure_pair_installed(from_code, to_code)
    loop = asyncio.get_running_loop()

    def _on_index(i: int, total: int) -> None:
        asyncio.run_coroutine_threadsafe(on_progress(i, total), loop)

    def _on_log_sync(msg: str) -> None:
        if on_log:
            asyncio.run_coroutine_threadsafe(on_log(msg), loop)

    return await asyncio.to_thread(
        _translate_sync,
        segments=segments,
        from_code=from_code,
        to_code=to_code,
        on_index=_on_index,
        on_log=_on_log_sync,
    )

