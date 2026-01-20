from __future__ import annotations

import sys
from pathlib import Path

# Ensure `backend.*` namespace package imports work even if pytest picks `backend/`
# as rootdir (and thus doesn't include the repo root on sys.path).
REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

