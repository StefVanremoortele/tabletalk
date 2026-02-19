# Quickstart: Playground Feed and Pause Reliability

## Prerequisites

1. Install dependencies.

```powershell
cd C:\Users\clydez\source\repos\tabletalk
pip install -r C:\Users\clydez\source\repos\tabletalk\requirements.txt
```

2. Ensure local model/config are present.

```text
C:\Users\clydez\source\repos\tabletalk\model
C:\Users\clydez\source\repos\tabletalk\config.json
```

## Run Playground

```powershell
cd C:\Users\clydez\source\repos\tabletalk
python main.py --playground
```

## Validate Feed and Pause Behavior

1. Speak a short phrase once while listening.
- Verify captured words are appended once.
- Verify refresh cycles do not duplicate prior entries.

2. Press Pause and speak several phrases.
- Verify no new feed entries appear while paused.

3. Press Resume and speak again.
- Verify only newly captured words appear after resume.
- Verify feed order remains chronological.

4. Repeat pause/resume cycles for several minutes.
- Verify no stale replay and no pause-state mismatch.

## Automated Checks

```powershell
cd C:\Users\clydez\source\repos\tabletalk
pytest
ruff check .
```

## Notes

- This fix is local runtime behavior only; no external service deployment is required.
- Manual validation is required for interactive pause/feed UX behavior.

## Validation Results (2026-02-19)

- `pytest`: PASS (`21 passed`)
- Targeted integration tests:
  - `tests/integration/test_playground_feed_dedup.py`: PASS
  - `tests/integration/test_playground_pause_feed_gate.py`: PASS
  - `tests/integration/test_playground_pause_resume_stability.py`: PASS
- `python -m py_compile ...`: PASS
- `ruff check .`: BLOCKED (`ruff` command not installed in current environment)
- `python main.py --playground`: PARTIAL (playground/GUI startup observed; command timed out after 10s during active run)
