# SubtitlesTools (Local Video/Audio → SRT)

Local-only web app to generate `.srt` subtitles from a video or audio file using offline speech-to-text (faster-whisper) and optional offline translation (Argos Translate).

## Prerequisites
- Python 3.10+ recommended (project code targets Python 3.9+)
- Node.js 18+
- `ffmpeg` installed and available on PATH

### ffmpeg install hints
- macOS: `brew install ffmpeg`
- Windows: `choco install ffmpeg` (or download from ffmpeg.org and add to PATH)
- Linux (Debian/Ubuntu): `sudo apt-get install ffmpeg`

## Quickstart (Dev)

### Backend
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

Open the UI at `http://localhost:5173`.

## Translation (Optional)
Translation uses Argos Translate and requires local language model packages installed.

Check installed pairs:
```bash
curl http://localhost:8000/api/translate/languages
```

Install models (one option):
```bash
pip install argostranslate
argospm update
argospm install translate-en_es
```

## Notes
- First transcription run may download the selected Whisper model; this can take time and disk space.
- Output subtitles are written to `./data/outputs/{job_id}.srt`.

## Repo Structure
- `backend/`: FastAPI server + job worker pipeline
- `frontend/`: React/Vite UI
- `data/`: local runtime data (uploads/outputs/logs/jobs.json)
