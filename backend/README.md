# Backend (FastAPI)

## Run (Dev)
```bash
python3 -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

## Notes
- Uploads: `./data/uploads`
- Outputs: `./data/outputs`
- Jobs metadata: `./data/jobs.json`

## Tests (Optional)
```bash
pip install -r requirements.txt -r requirements-dev.txt
pytest
```

