# Project Plan: SubtitlesTools (Local Video/Audio → SRT)

## 0. Research (Sources)
- FastAPI WebSockets: https://fastapi.tiangolo.com/advanced/websockets/
- FastAPI file uploads (`UploadFile`): https://fastapi.tiangolo.com/tutorial/request-files/
- FastAPI background tasks: https://fastapi.tiangolo.com/tutorial/background-tasks/
- faster-whisper usage & model options: https://github.com/SYSTRAN/faster-whisper
- Argos Translate offline translation: https://github.com/argosopentech/argos-translate
- pysubs2 SRT writing/editing: https://github.com/tkarabela/pysubs2

## 1. Overview
- **Description:** Local-only app that converts an uploaded video/audio file into `.srt` subtitles with timestamps aligned to the original timeline (starts at `t=0`), using `ffmpeg` + `faster-whisper`, with optional offline translation via Argos Translate.
- **Goals:** Cross-platform (Windows/macOS/Linux), robust for large files (stream to disk), real-time progress updates (WebSocket), and easy local setup.
- **Target Users:** Content creators, editors, and anyone needing offline subtitle generation.

## 2. Tech Stack
| Layer | Technology | Version | Reason |
|-------|------------|---------|--------|
| Frontend | React + Vite + TypeScript | Node 18+ | Simple local SPA, fast dev server |
| Backend | FastAPI + Uvicorn | Python 3.9+ (recommended 3.10+) | Async API + WebSocket support |
| Database | `./data/jobs.json` | N/A | Lightweight local persistence |
| Other | `ffmpeg` | system PATH | Reliable audio extraction/normalization |
| Other | `faster-whisper` | PyPI | Offline STT with timestamps |
| Other | `argostranslate` | PyPI | Optional offline translation |
| Other | `pysubs2` | PyPI | Correct SRT formatting and writing |
| Other | `aiofiles` | PyPI | Async streaming file writes |

## 3. Architecture
```text
Browser (React/Vite)
  ├─ POST /api/jobs (multipart upload)
  ├─ WS /ws/jobs/{job_id}  ← realtime status/progress updates
  └─ GET /api/jobs/{job_id}/download (SRT)

FastAPI (local server)
  ├─ Save upload → ./data/uploads/{job_id}/...
  ├─ Background worker per job:
  │    1) ffmpeg normalize to WAV mono 16k
  │    2) faster-whisper transcribe (no VAD by default)
  │    3) optional argostranslate translate per segment
  │    4) pysubs2 write SRT → ./data/outputs/{job_id}.srt
  ├─ Job metadata persisted → ./data/jobs.json
  └─ Job logs → ./data/logs/{job_id}.log
```

## 4. Components
### 4.1 Backend: API + WebSocket
- **Purpose:** Receive uploads, create jobs, expose job status and SRT download, push progress via WS.
- **Tech:** FastAPI, Uvicorn, `websockets`.
- **Dependencies:** `python-multipart`, `aiofiles`.

### 4.2 Backend: Media normalization
- **Purpose:** Convert input to consistent WAV mono 16k for stable STT timing.
- **Tech:** `ffmpeg`.
- **Dependencies:** OS `ffmpeg` installed and on PATH.

### 4.3 Backend: Speech-to-text (STT)
- **Purpose:** Produce timestamped segments aligned to media timeline.
- **Tech:** `faster-whisper` (`WhisperModel`), model caching per (size, device, compute_type).
- **Dependencies:** Downloaded model weights; optional CUDA runtime if GPU used.

### 4.4 Backend: Translation (optional)
- **Purpose:** Translate segment text while preserving timestamps.
- **Tech:** `argostranslate`.
- **Dependencies:** Installed local language pair packages (`.argosmodel`).

### 4.5 Backend: Subtitle writer
- **Purpose:** Generate valid `.srt` with correct time format and ordering.
- **Tech:** `pysubs2`.
- **Dependencies:** None beyond Python package.

### 4.6 Frontend: Local GUI
- **Purpose:** Upload media, choose options (language, translate, model, device), watch progress, download SRT.
- **Tech:** React + Vite + TypeScript; WebSocket client with polling fallback.
- **Dependencies:** None beyond npm packages.

## 5. Pipeline
- **Dev Workflow:** Run backend (`uvicorn`) + frontend (`vite`) locally; frontend proxies `/api` and `/ws` to backend in dev.
- **CI/CD:** None initially (local-only tool).
- **Testing:** Lightweight backend unit tests for SRT generation & job model validation; manual end-to-end run instructions.

## 6. Timeline
| Phase | Description | Agent Estimate | Solo Dev Estimate |
|-------|-------------|----------------|-------------------|
| 1 | Scaffold repo structure + docs | 15–30 min | 1–2 hrs |
| 2 | Backend API + job system + WS | 1–2 hrs | 4–8 hrs |
| 3 | Media + STT + translation + SRT | 2–4 hrs | 1–2 days |
| 4 | Frontend UI + WS progress + download | 2–4 hrs | 1–2 days |
| 5 | Tests + polish | 1–2 hrs | 4–8 hrs |

**Note:** Agent Estimate = time with AI assistance, Solo Dev Estimate = time for human developer working alone

## 7. Risks & Mitigations
| Risk | Impact | Mitigation |
|------|--------|------------|
| `ffmpeg` missing | Jobs fail during normalization | Detect early, fail with OS-specific install hints |
| Large model downloads | Slow first run | Default to `small`, cache models, document disk usage |
| GPU runtime mismatch | CUDA mode fails | Default CPU, validate device setting, document requirements |
| Translation models not installed | Translate step fails | Provide `/api/translate/languages` and clear install instructions |
| Timeline drift | Subtitles out of sync | Disable VAD by default; do not trim audio; preserve timestamps |

