# Agent Log

## Info
- **Timestamp:** 20/01/2026 14:16:56
- **Step:** Step 4
- **Type:** Step Complete
- **Summary:** Add background job pipeline: ffmpeg normalize + faster-whisper STT

## Completed Tasks
- [x] Added ffmpeg normalization to WAV mono 16k (no trimming)
- [x] Added faster-whisper STT with model caching and no VAD by default
- [x] Added background worker per job with progress updates and job logs
- [x] Generate SRT output (no-translate path) and expose via download endpoint

## Files Changed
| File | Action |
|------|--------|
| `backend/app/config.py` | Modified |
| `backend/app/media.py` | Modified |
| `backend/app/stt.py` | Modified |
| `backend/app/subtitles.py` | Modified |
| `backend/app/jobs.py` | Modified |
| `backend/app/api.py` | Modified |
| `todolist.md` | Modified |
| `AgentLogs/20012026141656_step-4-media-stt-pipeline.md` | Created |

## Notes
- Job outputs: `./data/outputs/{job_id}.srt`
- Job logs: `./data/logs/{job_id}.log`
- Translation is implemented in the next milestone.

## Issues/Blockers
- None

