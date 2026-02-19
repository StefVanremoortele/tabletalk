# Legacy Shims

These root-level modules are compatibility shims that re-export the new package layout.

Remove these files once all imports use the `tabletalk.*` package paths:

- audio_preprocessor.py
- hum_detector.py
- voice_engine.py
- command_router.py
- key_sender.py
- window_detector.py
- playground.py
- playground_config.py

Recommended cleanup steps:

1. Search for old imports:
   - `from voice_engine import ...`
   - `from hum_detector import ...`
   - `import command_router`
2. Replace with `tabletalk.*` equivalents.
3. Run a quick smoke test (`python main.py` and `python main.py --playground`).
4. Delete the shim files above.
