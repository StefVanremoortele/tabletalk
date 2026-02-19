# Implementation Plan: Playground Audio Monitoring GUI

**Branch**: `001-playground-audio-gui` | **Date**: 2026-02-19 | **Spec**: `C:\Users\clydez\source\repos\tabletalk\specs\001-playground-audio-gui\spec.md`  
**Input**: Feature specification from `C:\Users\clydez\source\repos\tabletalk\specs\001-playground-audio-gui\spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/plan-template.md` for the execution workflow.

## Summary

Add a local playground GUI that exposes live hum intensity, microphone level, and a chronological captured-word feed so users can validate recognition conditions quickly and continuously during testing.

## Technical Context

**Language/Version**: Python 3.x  
**Primary Dependencies**: `vosk`, `sounddevice`, `numpy`, `scipy`, Python standard GUI toolkit (Tkinter)  
**Storage**: In-memory session state only for live UI diagnostics; existing `C:\Users\clydez\source\repos\tabletalk\config.json` remains unchanged  
**Testing**: `pytest` (unit/integration), targeted manual playground smoke run, `ruff check .` when available  
**Target Platform**: Windows desktop (local operator use)  
**Project Type**: Single Python desktop/CLI application  
**Performance Goals**: Visual meters and word feed update at least once per second; interface remains responsive for >=10-minute runs  
**Constraints**: Offline local execution, no network dependency, graceful handling of missing audio input, bounded feed history to 200 entries  
**Scale/Scope**: One local user, one active playground session, one live meter pair (hum/mic) plus one rolling word feed

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

Pre-Phase-0 gate status: PASS WITH NOTE  
- `C:\Users\clydez\source\repos\tabletalk\.specify\memory\constitution.md` is a template placeholder without enforceable principles or governance values.  
- No explicit constitutional constraints are currently defined that would block research/design.

Post-Phase-1 gate status: PASS WITH NOTE  
- Phase 0 and Phase 1 artifacts are complete and contain no unresolved clarifications.  
- No constitutional rule violations are identifiable because the constitution has not yet been concretely defined.

## Project Structure

### Documentation (this feature)

```text
specs/001-playground-audio-gui/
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
|-- contract/
|-- integration/
`-- test_voice_engine.py

main.py
config.json
specs/001-playground-audio-gui/
```

**Structure Decision**: Keep the existing single-project Python structure and implement GUI monitoring behavior inside `tabletalk/playground/` while validating behavior through the existing `tests/` layout.

## Complexity Tracking

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
| None | N/A | N/A |
