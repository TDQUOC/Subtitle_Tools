# Agent Log

## Info
- **Timestamp:** 21/01/2026 20:49:40
- **Step:** Enhancement
- **Type:** Feature Complete
- **Summary:** Implemented real-time logs streaming from backend (ffmpeg, whisper, argos) to frontend via WebSocket

## Completed Tasks
- [x] Added `log` field to `JobWsMessage` model in models.py
- [x] Updated `save_and_publish()` to accept log parameter in jobs.py
- [x] Added `_broadcast_log()` helper function in jobs.py
- [x] Modified `normalize_to_wav_mono_16k()` in media.py to support `on_log` callback
- [x] Implemented async stream reading for ffmpeg stdout/stderr
- [x] Updated `_transcribe_sync()` and `transcribe_with_progress()` in stt.py with on_log callback
- [x] Updated `_translate_sync()` and `translate_segments_with_progress()` in translate.py with on_log callback
- [x] Updated `WsJobMessage` type in api.ts to include `log` field
- [x] Completely rewrote ProgressPanel.tsx to display real-time logs with color coding

## Files Changed
| File | Action |
|------|--------|
| `backend/app/models.py` | Modified - Added log field to JobWsMessage |
| `backend/app/jobs.py` | Modified - Added _broadcast_log(), on_log callbacks for ffmpeg/whisper/argos |
| `backend/app/media.py` | Modified - Async streaming for ffmpeg output, on_log callback |
| `backend/app/stt.py` | Modified - Added on_log callback for transcription progress |
| `backend/app/translate.py` | Modified - Added on_log callback for translation progress |
| `frontend/src/api.ts` | Modified - Added log field to WsJobMessage type |
| `frontend/src/components/ProgressPanel.tsx` | Modified - Full rewrite with logs display, color coding, auto-scroll |

## Notes
- Logs are color-coded by source:
  - 🔵 Blue: ffmpeg logs
  - 🟢 Green: whisper logs
  - 🟡 Yellow: argos translate logs
  - 🔴 Red: error logs
- Logs auto-scroll to bottom for real-time viewing
- Maximum 100 log lines kept in memory to prevent memory issues
- Logs reset when starting a new job
- ffmpeg logs capture both stdout (progress) and stderr (detailed info)
- Whisper logs show: model loading, transcription start, detected language, segment preview
- Argos logs show: translation start, progress every 10 segments, completion

## Issues/Blockers
None
