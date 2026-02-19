# Implementation Plan: Playground Audio Spectrum Analyzer and Preprocessing Controls

**Branch**: `[001-audio-spectrum-config]` | **Date**: 2026-02-19 | **Spec**: `C:\Users\clydez\source\repos\tabletalk\specs\001-audio-spectrum-config\spec.md`
**Input**: Feature specification from `C:\Users\clydez\source\repos\tabletalk\specs\001-audio-spectrum-config\spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/plan-template.md` for the execution workflow.

## Summary

Add a live playground audio spectrum view that makes low/high energy visibly distinguishable and add playground controls for all `settings.audio_preprocessing` properties, with apply/save flows and blocking validation before invalid settings can affect runtime or persisted config.

## Technical Context

**Language/Version**: Python 3.x  
**Primary Dependencies**: vosk, sounddevice, numpy, scipy, Tkinter (stdlib)  
**Storage**: JSON configuration file at `C:\Users\clydez\source\repos\tabletalk\config.json` plus in-memory runtime state  
**Testing**: pytest (`tests/contract`, `tests/integration`, existing regression suites)  
**Target Platform**: Desktop runtime with Tkinter GUI and microphone input  
**Project Type**: Single Python application package (`tabletalk/`)  
**Performance Goals**: Spectrum and meter visuals update within one GUI refresh cycle; apply setting changes in-session without restart beyond existing apply flow  
**Constraints**: Preserve existing playground diagnostics and pause/resume behavior; enforce valid preprocessing ranges/order before apply/save; no new external services  
**Scale/Scope**: One local-user playground feature slice (spectrum visualization + preprocessing controls + validation/persistence)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- Pre-Phase-0 gate evaluation: PASS WITH NOTE.
- `C:\Users\clydez\source\repos\tabletalk\.specify\memory\constitution.md` is currently a template with placeholders and no enforceable project-specific mandates.
- Applied gate policy for this plan:
- No conflicts with mandatory spec requirements.
- No added architectural complexity outside existing playground/controller/config boundaries.
- No unresolved `NEEDS CLARIFICATION` entries in Technical Context.

## Project Structure

### Documentation (this feature)

```text
specs/001-audio-spectrum-config/
|- plan.md
|- research.md
|- data-model.md
|- quickstart.md
|- contracts/
|  `- playground-audio-spectrum-controls.openapi.yaml
|- checklists/
|  `- requirements.md
`- tasks.md
```

### Source Code (repository root)

```text
tabletalk/
|- app.py
|- cli.py
|- audio/
|  `- preprocessor.py
|- config/
|  `- loader.py
|- playground/
|  |- config.py
|  |- controller.py
|  `- gui.py
|- recognition/
|  |- engine.py
|  `- hum_detector.py
`- routing/

tests/
|- contract/
|- helpers/
|- integration/
`- test_voice_engine.py
```

**Structure Decision**:
- Use the existing single-package Python structure and extend playground/controller/config pathways.
- Keep the visualization/control flow local to playground modules and runtime config helpers.
- Add contract and integration tests to protect payload shape, validation behavior, and regression boundaries.

## Phase 0 Research Plan

- Confirm spectrum display semantics that map directly to live input rather than derived command states.
- Define full audio preprocessing control surface from `settings.audio_preprocessing`.
- Define validation boundaries that prevent invalid bandpass/noise-gate/normalization settings from being applied or saved.
- Confirm UI update cadence that preserves readability without degrading existing monitoring widgets.

## Phase 1 Design Plan

- Produce `data-model.md` for spectrum snapshots, preprocessing settings, and validation outcomes.
- Produce `contracts/playground-audio-spectrum-controls.openapi.yaml` for monitor and settings actions.
- Produce `quickstart.md` covering spectrum verification, apply/save, validation blocking, and persistence checks.
- Run `.specify/scripts/powershell/update-agent-context.ps1 -AgentType codex` to refresh agent context.

## Phase 2 Planning Preview

- Break implementation into controller signal generation, GUI spectrum rendering, preprocessing control/edit flows, validation, and persistence.
- Prioritize P1 spectrum visibility and baseline read fidelity first.
- Follow with P2 editing/apply flows, then P3 save/reload and regression hardening.
- Generate executable tasks in `/speckit.tasks`.

## Constitution Check (Post-Design)

- Post-Phase-1 re-check: PASS WITH NOTE.
- Produced artifacts remain within existing local-app architecture and avoid new governance concerns.
- Constitution file remains a placeholder template; no enforceable violations were introduced.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
