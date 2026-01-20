# Agent Log

## Info
- **Timestamp:** 20/01/2026 14:28:06
- **Step:** Step 6 (Follow-up)
- **Type:** Bug Fix
- **Summary:** Ensure pytest can import backend modules

## Completed Tasks
- [x] Added `backend/tests/conftest.py` to include repo root on `sys.path`

## Files Changed
| File | Action |
|------|--------|
| `backend/tests/conftest.py` | Created |
| `AgentLogs/20012026142806_fix-pytest-syspath.md` | Created |

## Notes
- This avoids import errors when pytest chooses `backend/` as its rootdir.

## Issues/Blockers
- None

