# Implementation Plan: Real-Time Speech Overlay Bubble

**Branch**: `[001-word-hum-overlay]` | **Date**: 2026-02-19 | **Spec**: `C:\Users\clydez\source\repos\tabletalk\specs\001-word-hum-overlay\spec.md`
**Input**: Feature specification from `C:\Users\clydez\source\repos\tabletalk\specs\001-word-hum-overlay\spec.md`

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/plan-template.md` for the execution workflow.

## Summary

Add a top-center desktop overlay bubble that displays the latest recognized word or `hum`, keeps it visible for 0.5 seconds, fades it out, and immediately replaces text/timing when a newer event arrives.

## Technical Context

**Language/Version**: Python 3.x  
**Primary Dependencies**: vosk, sounddevice, numpy, scipy, Tkinter (stdlib)  
**Storage**: In-memory runtime state only; existing `C:\Users\clydez\source\repos\tabletalk\config.json` remains unchanged  
**Testing**: pytest (contract + integration suites)  
**Target Platform**: Windows desktop (primary target)  
**Project Type**: Single Python application package (`tabletalk/`)  
**Performance Goals**: Overlay shows the newest event with no perceptible lag and transitions out smoothly after 0.5 seconds  
**Constraints**: Single visible bubble; text replacement must be immediate during active display/fade; must not block audio capture/dispatch loop  
**Scale/Scope**: Single-user local runtime; event-driven updates for recognized word and hum outcomes only

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

- Pre-Phase-0 gate evaluation: PASS WITH NOTE.
- `C:\Users\clydez\source\repos\tabletalk\.specify\memory\constitution.md` currently contains placeholder template content, not enforceable project-specific governance rules.
- Applied gate policy for this plan:
- No conflict with accepted feature scope in `spec.md`.
- No unjustified architecture expansion (overlay stays within existing local application boundaries).
- No unresolved `NEEDS CLARIFICATION` markers remain.

## Project Structure

### Documentation (this feature)

```text
specs/001-word-hum-overlay/
|- plan.md
|- research.md
|- data-model.md
|- quickstart.md
|- contracts/
|  `- overlay-bubble.openapi.yaml
|- checklists/
|  `- requirements.md
`- tasks.md
```

### Source Code (repository root)

```text
tabletalk/
|- app.py
|- cli.py
|- recognition/
|  `- engine.py
|- ui/
|  `- overlay.py                # new overlay bubble runtime module
|- playground/
|  |- controller.py
|  `- gui.py
`- routing/

tests/
|- contract/
|  `- test_overlay_bubble_contract.py
`- integration/
   `- test_overlay_bubble_behavior.py
```

**Structure Decision**:
- Keep the existing single-package Python app structure.
- Introduce overlay UI runtime in `tabletalk/ui/overlay.py` and wire events from recognition callbacks in app runtime flow.
- Add focused contract and integration coverage for text replacement, hold timer reset, and fade behavior.

## Phase 0 Research Plan

- Confirm best-practice event handoff from recognition callbacks to UI updates without blocking audio processing.
- Define deterministic timing semantics for hold window and fade transition reset when overlapping events occur.
- Define top-center placement behavior and bounded rendering rules for readability and non-obtrusive display.

## Phase 1 Design Plan

- Produce `data-model.md` for `OverlayEvent`, `OverlayDisplayState`, and `OverlayTimingWindow`.
- Produce `contracts/overlay-bubble.openapi.yaml` for event ingestion, state inspection, and lifecycle commands.
- Produce `quickstart.md` with local verification flow for word/hum display, replacement during active bubble, and fade-out timing.
- Run `.specify/scripts/powershell/update-agent-context.ps1 -AgentType codex` and capture updates.

## Phase 2 Planning Preview

- Implement overlay component lifecycle (show, replace, hold, fade, hide).
- Wire recognized-word and hum events into overlay publisher path.
- Add automated coverage for replacement priority and timing guarantees.
- Generate actionable tasks in `/speckit.tasks`.

## Constitution Check (Post-Design)

- Post-Phase-1 re-check: PASS WITH NOTE.
- Design artifacts remain within existing project boundaries and introduce no governance conflicts.
- Constitution remains a placeholder template; no additional rule violations identified.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

| Violation | Why Needed | Simpler Alternative Rejected Because |
|-----------|------------|-------------------------------------|
