# Implementation Plan: Voice Keystroke Mapping

**Branch**: `001-voice-keystroke-mapping` | **Date**: 2026-02-19 | **Spec**: `C:\Users\clydez\source\repos\tabletalk\specs\001-voice-keystroke-mapping\spec.md`  
**Input**: Feature specification from `C:\Users\clydez\source\repos\tabletalk\specs\001-voice-keystroke-mapping\spec.md`

## Summary

Deliver a reliable local voice and hum trigger system that maps recognized input to keystrokes for a selected poker window, while completing refactor cleanup by removing obsolete root-level compatibility shim modules after import migration verification.

## Technical Context

**Language/Version**: Python 3.x  
**Primary Dependencies**: `vosk`, `sounddevice`, `numpy`, `scipy`  
**Storage**: JSON file at `C:\Users\clydez\source\repos\tabletalk\config.json` + in-memory runtime state  
**Testing**: `pytest` for unit/integration coverage; `ruff check .` for static checks; runtime smoke tests via `python main.py` and `python main.py --playground`  
**Target Platform**: Windows desktop (focus: online poker clients on Windows 10/11)  
**Project Type**: Single Python desktop/CLI application  
**Performance Goals**: Keystroke dispatch within 1 second for mapped voice/hum events (AC-001, AC-002); >=95% mapped trigger accuracy in quiet environment (SC-001)  
**Constraints**: Offline local recognition, strict routing only to selected target window, pause/resume safety, unmapped input must be ignored, cleanup must not regress current entrypoint behavior  
**Scale/Scope**: Single local user/session; multiple detected poker windows; one active target window at a time; bounded mapping configuration

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

Pre-Phase-0 gate status: PASS WITH NOTE  
- `C:\Users\clydez\source\repos\tabletalk\.specify\memory\constitution.md` is a placeholder template with no enforceable principles or named governance rules.  
- No explicit constitutional constraints are currently violated by this plan.

Post-Phase-1 gate status: PASS WITH NOTE  
- Design artifacts (research/data model/contracts/quickstart) remain consistent with available project guidance.  
- No unresolved clarifications remain in this plan cycle.

## Project Structure

### Documentation (this feature)

```text
specs/001-voice-keystroke-mapping/
|-- plan.md
|-- research.md
|-- data-model.md
|-- quickstart.md
|-- contracts/
|   `-- openapi.yaml
`-- tasks.md
```

### Source Code (repository root)

```text
tabletalk/
|-- app.py
|-- cli.py
|-- audio/
|-- config/
|-- playground/
|-- recognition/
`-- routing/

tests/
`-- test_voice_engine.py

main.py
config.json
docs/legacy-shims.md

# Root shim modules planned for removal after import migration checks:
# audio_preprocessor.py, hum_detector.py, voice_engine.py,
# command_router.py, key_sender.py, window_detector.py,
# playground.py, playground_config.py
```

**Structure Decision**: Single-project Python layout with domain packages under `tabletalk/`, tests under `tests/`, and temporary root compatibility shims removed as final cleanup once import usage is fully migrated.

## Complexity Tracking

No constitution violations requiring justification.