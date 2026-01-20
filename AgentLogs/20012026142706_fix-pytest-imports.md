# Agent Log

## Info
- **Timestamp:** 20/01/2026 14:27:06
- **Step:** Step 6 (Follow-up)
- **Type:** Bug Fix
- **Summary:** Fix pytest imports to work from repo root

## Completed Tasks
- [x] Updated backend unit test imports to use `backend.app.*` so pytest can run with rootdir at repo root

## Files Changed
| File | Action |
|------|--------|
| `backend/tests/test_subtitles.py` | Modified |
| `AgentLogs/20012026142706_fix-pytest-imports.md` | Created |

## Notes
- Pytest root discovery uses the repo `.git` root, so `import app` can fail unless `backend/` is on `sys.path`.

## Issues/Blockers
- None

