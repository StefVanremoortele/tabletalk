# Quickstart: Voice Keystroke Mapping and Shim Cleanup

## Prerequisites

1. Install dependencies.

```powershell
cd C:\Users\clydez\source\repos\tabletalk
pip install -r C:\Users\clydez\source\repos\tabletalk\requirements.txt
```

2. Ensure the Vosk model exists.

```text
C:\Users\clydez\source\repos\tabletalk\model
```

3. Confirm runtime config file exists.

```text
C:\Users\clydez\source\repos\tabletalk\config.json
```

## Verify Legacy Import Migration

1. Search for imports that still use root shim modules.

```powershell
cd C:\Users\clydez\source\repos\tabletalk
rg "from (voice_engine|hum_detector|audio_preprocessor|command_router|key_sender|window_detector|playground|playground_config) import|import (voice_engine|hum_detector|audio_preprocessor|command_router|key_sender|window_detector|playground|playground_config)"
```

2. Replace legacy imports with package paths under `tabletalk.*`.

## Validate Core Behavior

1. Run tests and linting.

```powershell
cd C:\Users\clydez\source\repos\tabletalk
pytest
ruff check .
```

2. Run application smoke tests.

```powershell
cd C:\Users\clydez\source\repos\tabletalk
python main.py
python main.py --playground
```

3. Validate feature outcomes.

- Mapped voice command sends expected keystroke to selected table.
- Mapped hum signal sends expected keystroke to selected table.
- Paused listening sends no keystrokes.
- Unmapped input is ignored.

## Cleanup Step

After migration verification passes, delete root shim modules documented in `C:\Users\clydez\source\repos\tabletalk\docs\legacy-shims.md`.

## Validation Results (2026-02-19)

- `scripts/find_legacy_imports.ps1`: PASS (`No legacy imports found.`)
- `pytest -q`: PASS (`18 passed`)
- `ruff check .`: BLOCKED (`ruff` command not installed in current environment)
- `python main.py`: PARTIAL (startup successful, microphone open failed with PortAudio host error -9999)
- `python main.py --playground`: PARTIAL (playground booted, microphone open failed with PortAudio host error -9999)
