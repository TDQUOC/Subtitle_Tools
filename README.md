# SubtitlesTools (Local Video/Audio → SRT)

Local-only web app to generate `.srt` subtitles from a video or audio file using offline speech-to-text (faster-whisper) and optional offline translation (Argos Translate).

## Prerequisites
- Python 3.10+ recommended (project code targets Python 3.9+)
- Node.js 18+
- `ffmpeg` (see installation options below)

### ffmpeg Installation

#### Option 1: Portable (Windows - Recommended)
Download ffmpeg from [ffmpeg.org](https://ffmpeg.org/download.html) and extract to project root:
```
SubtitlesTools/
├── ffmpeg-xxx-full_build/
│   └── bin/
│       ├── ffmpeg.exe    ← Auto-detected
│       ├── ffplay.exe
│       └── ffprobe.exe
├── backend/
├── frontend/
└── ...
```
The app will automatically detect and use `ffmpeg.exe` from this location.

#### Option 2: System Install
- **macOS**: `brew install ffmpeg`
- **Windows**: `choco install ffmpeg` or add ffmpeg to PATH
- **Linux (Debian/Ubuntu)**: `sudo apt-get install ffmpeg`

## Quickstart (Dev)

### Run Both Backend & Frontend (Single Command)

**macOS/Linux:**
```bash
cd backend && source .venv/bin/activate && uvicorn app.main:app --reload --port 8000 & cd ../frontend && npm run dev
```

**Windows (PowerShell):**
```powershell
Start-Process -NoNewWindow powershell -ArgumentList "cd backend; .\.venv\Scripts\activate; uvicorn app.main:app --reload --port 8000"; cd frontend; npm run dev
```

**Windows (CMD):**
```cmd
start /B cmd /c "cd backend && .venv\Scripts\activate && uvicorn app.main:app --reload --port 8000" && cd frontend && npm run dev
```

Open the UI at `http://localhost:5173`.

---

### Manual Setup (First Time)

#### Backend
```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

#### Frontend
```bash
cd frontend
npm install
npm run dev
```

## Download Models

All models are stored locally in `./models/` folder (portable across machines).

### Whisper Models (Speech-to-Text)

**macOS/Linux:**
```bash
./scripts/download_whisper_models.sh --recommended   # Download recommended (tiny,base,small,medium,large-v3)
./scripts/download_whisper_models.sh small           # Download specific model
./scripts/download_whisper_models.sh --all           # Download ALL models
./scripts/download_whisper_models.sh --list          # List available models
```

**Windows (PowerShell):**
```powershell
.\scripts\download_whisper_models.ps1 -Recommended   # Download recommended
.\scripts\download_whisper_models.ps1 small          # Download specific model
.\scripts\download_whisper_models.ps1 -All           # Download ALL models
```

### Argos Translate Models (Translation)

**macOS/Linux:**
```bash
./scripts/download_argos_models.sh --recommended     # Download recommended pairs (en↔vi,zh,ja,ko,fr,de,es,it,pt,ru)
./scripts/download_argos_models.sh en vi             # Download specific pair
./scripts/download_argos_models.sh --all             # Download ALL pairs (~100+)
./scripts/download_argos_models.sh --installed       # List installed pairs
```

**Windows (PowerShell):**
```powershell
.\scripts\download_argos_models.ps1 -Recommended     # Download recommended pairs
.\scripts\download_argos_models.ps1 -From en -To vi  # Download specific pair
.\scripts\download_argos_models.ps1 -All             # Download ALL pairs
.\scripts\download_argos_models.ps1 -Installed       # List installed pairs
```

**Check installed pairs via API:**
```bash
curl http://localhost:8000/api/translate/languages
```

## Notes
- First transcription run may download the selected Whisper model; this can take time and disk space.
- Output subtitles are written to `./data/outputs/{job_id}.srt`.
- All models are stored locally in `./models/` folder (portable across machines).

## Repo Structure
```
SubtitlesTools/
├── backend/          # FastAPI server + job worker pipeline
├── frontend/         # React/Vite UI
├── data/             # Runtime data (uploads/outputs/logs/jobs.json)
├── models/           # AI Models (auto-downloaded)
│   ├── whisper/      # Faster-Whisper STT models
│   └── argos-translate/  # Argos translation models
├── scripts/          # Helper scripts for downloading models
└── ffmpeg-xxx/       # (Optional) Portable ffmpeg for Windows
```
