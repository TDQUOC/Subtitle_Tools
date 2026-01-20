# Project Todolist

## Status Legend
| Status | Meaning |
|--------|---------|
| PENDING | Not started |
| IN PROCESS | Currently working |
| DONE | Completed |
| SKIP | Skipped (reason required) |

---

## Step 1: Scaffold Monorepo Structure
**Description:** Create backend/frontend folder structure, baseline configs, and local data directories.
**Status:** PENDING
**Estimate (Agent):** 20–40 min
**Estimate (Solo Dev):** 1–2 hrs

### Tasks:
- [ ] Create `/backend/app` module skeleton per `idea.md`
- [ ] Create `/frontend` Vite+React skeleton per `idea.md`
- [ ] Add `.github/AGENT_INSTRUCTIONS.md` (pointer to repo rules)
- [ ] Add root `README.md` skeleton and per-package READMEs

---

## Step 2: Backend API + Job Model + Storage
**Description:** Implement FastAPI app, job model, jobs persistence, and core REST endpoints.
**Status:** PENDING
**Estimate (Agent):** 1–2 hrs
**Estimate (Solo Dev):** 4–8 hrs

### Tasks:
- [ ] Implement `Job` + `JobParams` model
- [ ] Persist jobs to `./data/jobs.json`
- [ ] Implement `POST /api/jobs`, `GET /api/jobs/{job_id}`, `GET /api/jobs/{job_id}/download`
- [ ] Enable CORS for local dev (`localhost:5173`)

---

## Step 3: WebSocket Progress Updates
**Description:** Add WS endpoint and server push updates for job status/progress.
**Status:** PENDING
**Estimate (Agent):** 45–90 min
**Estimate (Solo Dev):** 2–4 hrs

### Tasks:
- [ ] Implement `WS /ws/jobs/{job_id}` with multi-client subscriptions
- [ ] Broadcast `{ job_id, status, step, progress, message }` on updates

---

## Step 4: Media + STT Pipeline (ffmpeg + faster-whisper)
**Description:** Normalize audio with ffmpeg, run transcription with faster-whisper, and compute progress tied to timeline.
**Status:** PENDING
**Estimate (Agent):** 2–4 hrs
**Estimate (Solo Dev):** 1–2 days

### Tasks:
- [ ] Stream upload to disk under `./data/uploads/{job_id}/...`
- [ ] Normalize audio to WAV mono 16k via ffmpeg
- [ ] Load/cache WhisperModel per (model_size, device, compute_type)
- [ ] Transcribe without VAD by default; update progress based on audio duration

---

## Step 5: Translation + SRT Writing
**Description:** Optional offline translation (Argos) and SRT generation via pysubs2 with correct timestamps.
**Status:** PENDING
**Estimate (Agent):** 1–2 hrs
**Estimate (Solo Dev):** 4–8 hrs

### Tasks:
- [ ] Implement `/api/translate/languages` (installed pairs)
- [ ] Translate per segment text while preserving timestamps
- [ ] Write `./data/outputs/{job_id}.srt` (UTF-8) and mark job done

---

## Step 6: Frontend UI + Docs + Tests
**Description:** Build the React UI with progress display and download, plus lightweight tests and complete docs.
**Status:** PENDING
**Estimate (Agent):** 2–4 hrs
**Estimate (Solo Dev):** 1–2 days

### Tasks:
- [ ] Implement Upload/Options/Progress/Result panels
- [ ] Connect to backend REST + WS; add polling fallback
- [ ] Add backend lightweight unit tests (SRT timestamps increasing)
- [ ] Finish READMEs with install/run instructions (ffmpeg, Python, Node)

---

## Step N: Testing & Deployment
**Status:** SKIP
**Skip Reason:** Local-only tool; deployment/hosting not required for initial MVP.

