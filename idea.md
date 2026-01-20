Implement a LOCAL-ONLY “Video/Audio → Subtitles (.srt)” app with:
- Local backend server (FastAPI) + local web GUI (React/Vite).
- Input: user uploads a VIDEO file or AUDIO file.
- Processing: extract/normalize audio (ffmpeg), run speech-to-text (faster-whisper), optionally translate offline (Argos Translate), output an SRT file with timestamps aligned to the original media timeline.
- UI: dropdown language (Auto-detect OR manual select), toggle Translate (if enabled show target language), model size select, device select (cpu/cuda if available), progress display, and download SRT.

Hard requirements:
1) Everything runs locally (no cloud APIs).
2) Output .srt timestamps must match the input video/audio timeline (start at t=0). No trimming unless user requests.
3) Provide real-time progress updates via WebSocket (or SSE if simpler, but prefer WebSocket).
4) Handle large files robustly (stream upload to disk, background job, progress updates).
5) Support both Windows/macOS/Linux.

Repo structure (monorepo):
/backend
  /app
    main.py
    api.py
    ws.py
    jobs.py
    stt.py
    translate.py
    subtitles.py
    media.py
    config.py
    models.py
    storage.py
  requirements.txt
  README.md
/frontend
  index.html
  vite.config.ts
  src/
    main.tsx
    App.tsx
    api.ts
    components/
      UploadPanel.tsx
      OptionsPanel.tsx
      ProgressPanel.tsx
      ResultPanel.tsx
  package.json
  README.md
README.md (root): how to install ffmpeg, run backend, run frontend.

Backend details (FastAPI):
- Dependencies: fastapi, uvicorn, python-multipart, websockets, pydantic, pysubs2, faster-whisper, argostranslate, aiofiles.
- Ensure uploads go to ./data/uploads and outputs to ./data/outputs, jobs metadata in ./data/jobs.json (or sqlite).
- Create a Job model:
  - id (uuid)
  - status: queued/running/succeeded/failed
  - progress: 0..100
  - step: "upload" | "extract_audio" | "stt" | "translate" | "write_srt" | "done"
  - created_at, updated_at
  - input_filename, input_path
  - normalized_audio_path
  - output_srt_path
  - params: language_mode ("auto" or "manual"), language_code, translate(bool), target_language_code, model_size, device, compute_type
  - error_message (optional)

API endpoints:
1) POST /api/jobs
   - multipart/form-data:
     - file: video/audio
     - language_mode: "auto" | "manual"
     - language_code: e.g. "vi", "en" (ignored if auto)
     - translate: "true"/"false"
     - target_language_code: e.g. "en" (required if translate=true)
     - model_size: "tiny"|"base"|"small"|"medium"|"large-v3" (default "small")
     - device: "cpu"|"cuda" (default "cpu")
     - compute_type: "int8"|"int8_float16"|"float16"|"float32" (default "int8" for cpu)
   - response: { job_id }

2) GET /api/jobs/{job_id}
   - returns Job JSON

3) GET /api/jobs/{job_id}/download
   - returns SRT file (Content-Disposition attachment)

4) GET /api/languages
   - return supported STT language list for UI (static list in code or read from faster-whisper known codes)
   - include "auto" option in frontend only

5) GET /api/translate/languages
   - return Argos installed language pairs (source/target). If none installed, return empty and a message.

WebSocket:
- WS /ws/jobs/{job_id}
- Server pushes JSON messages whenever job updates:
  { job_id, status, step, progress, message }
- Allow multiple clients to subscribe; store connections in memory by job_id.

Job execution:
- Implement a background worker (async task) started when POST /api/jobs is called.
- Steps:
  A) Save upload to disk safely.
  B) Normalize audio using ffmpeg:
     - If input is video: extract first audio stream and transcode to wav mono 16k.
     - If input is audio: transcode to wav mono 16k.
     - Command example:
       ffmpeg -y -i INPUT -map 0:a:0 -vn -ac 1 -ar 16000 -f wav OUTPUT_WAV
     - Capture stderr logs for debugging.
     - If ffmpeg not found, fail job with clear error and installation instructions.

  C) Speech-to-text using faster-whisper:
     - Load model once and cache per (model_size, device, compute_type) to speed up repeated requests.
     - Use WhisperModel from faster_whisper.
     - If language_mode=manual: pass language=language_code to transcribe.
     - If auto: do not force language (let model detect).
     - Disable VAD by default to avoid timeline drift; keep it optional (not in UI initially).
     - Get segments with start/end in seconds and text.

     Progress:
     - During STT: update progress periodically (rough estimate):
       - Use segment iteration count and/or audio duration (get duration from ffprobe or wave header).
       - Example: progress = 20 + 60 * (processed_seconds / total_seconds) clamped.

  D) Optional translate (Argos Translate) if translate=true:
     - Translate per segment text; preserve start/end.
     - Use Argos Python API.
     - If requested language pair not installed, fail with helpful instructions on how to install .argosmodel packages locally.
     - Add basic batching to speed: join N segment texts with delimiter, translate, then split back carefully (or keep per segment for simplicity).

  E) Write SRT with pysubs2:
     - Create SSAFile.
     - For each segment:
       - start_ms = round(start_sec * 1000)
       - end_ms = round(end_sec * 1000)
       - text = translated_text if translate else original text
       - Add SSAEvent(start=start_ms, end=end_ms, text=text)
     - Save as .srt in ./data/outputs/{job_id}.srt (UTF-8).
     - Ensure SRT numbering and time format correctness handled by pysubs2.
     - (Optional internal feature): support a global offset_ms in params (default 0) to shift subtitles if needed; use subs.shift(ms=offset_ms).

  F) Mark job succeeded and notify WS.

Edge cases & robustness:
- Large uploads: stream to disk using aiofiles.
- Clean up temp normalized wav optionally after job completes (keep by default for debugging).
- Concurrency: allow multiple jobs; use asyncio.Semaphore to limit number of simultaneous STT runs (configurable, default 1 on CPU).
- Security: since local-only, minimal, but still validate file type by extension and mime; prevent path traversal.
- Logging: store job logs to ./data/logs/{job_id}.log.

Frontend (React + Vite):
- Single page with:
  - UploadPanel: file picker (accept video/*, audio/*)
  - OptionsPanel:
    - Language dropdown: Auto + list (vi,en,ja,ko,zh,fr,de,es,...)
    - Toggle translate; if on, show target language dropdown
    - Model size dropdown (small default)
    - Device dropdown (cpu/cuda)
  - Start button to create job
  - ProgressPanel:
    - progress bar, current step label, last message
    - connect WS to /ws/jobs/{job_id} and update state
  - ResultPanel:
    - when succeeded show “Download SRT” button (GET /api/jobs/{job_id}/download)
    - show error message if failed

Frontend API glue:
- POST /api/jobs with FormData
- Then open WS and also poll GET /api/jobs/{job_id} as fallback if WS fails.

Docs:
- Root README: prerequisites (Python 3.10+, Node 18+, ffmpeg installed in PATH), install steps, run steps.
- Provide OS-specific ffmpeg install hints but avoid external services.

Acceptance tests (lightweight):
- Add a sample audio to /backend/tests/data (optional) and a minimal test script that:
  - runs normalize, STT, SRT creation, checks SRT file exists and has increasing timestamps.
- Manual testing instructions: open webapp, upload sample mp4, choose Auto language, no translate, verify SRT sync in VLC.

Implementation notes:
- Use absolute paths based on project root.
- Ensure CORS enabled for frontend dev server (localhost:5173).
- Keep configuration in backend/app/config.py with env overrides.
- Make sure WebSocket messages are JSON and resilient to disconnects.

Now implement the full project, with complete code for all files, ready to run.