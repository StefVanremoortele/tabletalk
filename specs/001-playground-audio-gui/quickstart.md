# Quickstart: Playground Audio Monitoring GUI

## Prerequisites

1. Install project dependencies.

```powershell
cd C:\Users\clydez\source\repos\tabletalk
pip install -r C:\Users\clydez\source\repos\tabletalk\requirements.txt
```

2. Ensure the local model and config are present.

```text
C:\Users\clydez\source\repos\tabletalk\model
C:\Users\clydez\source\repos\tabletalk\config.json
```

## Run the Playground GUI

1. Start playground mode.

```powershell
cd C:\Users\clydez\source\repos\tabletalk
python main.py --playground
```

2. Confirm visible diagnostics in the GUI.
- Hum noise gauge is visible and updates with background hum changes.
- Microphone level meter is visible and updates with speech/loudness changes.
- Captured words feed appends recognized words in chronological order.

## Validate Feature Outcomes

1. Run automated tests.

```powershell
cd C:\Users\clydez\source\repos\tabletalk
pytest
ruff check .
```

2. Execute manual validation scenarios.
- Start with active microphone and verify both meters update within 5 seconds.
- Speak a short phrase and verify words appear in order in the feed.
- Temporarily disconnect/disable microphone and verify GUI remains running with missing-input indication.
- Continue for 10 minutes and verify no UI freeze.

## Notes

- This feature is local and diagnostic; no external service deployment is required.
- Feed history is intentionally capped at 200 entries during each session.

## Validation Results (2026-02-19)

- `pytest`: PASS (`18 passed`)
- `ruff check .`: BLOCKED (`ruff` command not installed in current environment)
- `python main.py --playground`: PARTIAL (GUI/recognizer startup observed; command timed out after 10s during active run)
- `python main.py`: PARTIAL (startup works; microphone stream open failed with PortAudio host error -9999 in this environment)
