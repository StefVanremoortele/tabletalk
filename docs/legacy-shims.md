# Legacy Shims

Root-level shim modules from the refactor have been removed.

Current status:

- `audio_preprocessor.py`: removed
- `hum_detector.py`: removed
- `voice_engine.py`: removed
- `command_router.py`: removed
- `key_sender.py`: removed
- `window_detector.py`: removed
- `playground.py`: removed
- `playground_config.py`: removed

Verification workflow:

1. Run `scripts/find_legacy_imports.ps1` and confirm no legacy imports are reported.
2. Run `pytest` and `ruff check .`.
3. Run smoke tests (`python main.py`, `python main.py --playground`).
