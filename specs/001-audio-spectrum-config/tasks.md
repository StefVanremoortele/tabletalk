# Tasks: Playground Audio Spectrum Analyzer and Preprocessing Controls

**Input**: Design documents from `C:\Users\clydez\source\repos\tabletalk\specs\001-audio-spectrum-config\`
**Prerequisites**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `contracts/playground-audio-spectrum-controls.openapi.yaml`

**Tests**: No explicit TDD/test-first requirement was specified in the feature spec, so implementation tasks are prioritized; validation tasks are included in Polish.

**Organization**: Tasks are grouped by user story so each story can be implemented and validated independently.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: User story label (`[US1]`, `[US2]`, `[US3]`)
- Every task includes an exact file path

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Prepare docs and UI/config constants required by all stories.

- [X] T001 Align feature contract metadata and operation mapping in `specs/001-audio-spectrum-config/contracts/playground-audio-spectrum-controls.openapi.yaml`
- [X] T002 Add spectrum/preprocessing GUI constants in `tabletalk/playground/config.py`
- [X] T003 [P] Add quickstart verification command notes for this feature in `specs/001-audio-spectrum-config/quickstart.md`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Shared runtime/config primitives that all user stories depend on.

**CRITICAL**: No user story work starts until this phase is complete.

- [X] T004 Add audio preprocessing defaults/field list/get/set helpers in `tabletalk/playground/config.py`
- [X] T005 Add audio preprocessing validation + normalization result models in `tabletalk/playground/config.py`
- [X] T006 Add controller-level data models for `SpectrumSnapshot` and `SpectrumBand` in `tabletalk/playground/controller.py`
- [X] T007 Add controller APIs for `get_audio_spectrum`, `get_audio_preprocessing_settings`, `apply_audio_preprocessing_settings`, and `save_audio_preprocessing_settings` in `tabletalk/playground/controller.py`

**Checkpoint**: Shared config and controller APIs are ready for story implementation.

---

## Phase 3: User Story 1 - Visualize Live Frequency Balance (Priority: P1) MVP

**Goal**: Show a live low-to-high spectrum visualization with clear no-signal/low-signal behavior.

**Independent Test**: Run playground, provide low/high test sounds, and verify the spectrum view updates with dominant energy in expected regions and shows low/no-signal states when input stops.

- [X] T008 [US1] Add raw audio snapshot capture and spectrum computation path in `tabletalk/playground/controller.py`
- [X] T009 [US1] Extend controller audio callback handling to maintain latest spectrum state in `tabletalk/playground/controller.py`
- [X] T010 [US1] Add spectrum canvas/widget and labels to Live Audio section in `tabletalk/playground/gui.py`
- [X] T011 [US1] Render controller spectrum snapshot into GUI spectrum bars/curve during `_tick` in `tabletalk/playground/gui.py`
- [X] T012 [US1] Handle and display `active/low_signal/no_signal/degraded` spectrum states in `tabletalk/playground/gui.py`

**Checkpoint**: User Story 1 is independently functional.

---

## Phase 4: User Story 2 - Tune Audio Preprocessing in Playground (Priority: P2)

**Goal**: Expose all preprocessing fields in the GUI and support in-session apply with validation feedback.

**Independent Test**: Open preprocessing controls, edit each field, apply, and confirm runtime behavior updates in the same session; invalid values are blocked with clear messages.

- [X] T013 [P] [US2] Add preprocessing settings section UI inputs for all fields in `tabletalk/playground/gui.py`
- [X] T014 [US2] Add GUI collection/parsing helpers for preprocessing form input in `tabletalk/playground/gui.py`
- [X] T015 [US2] Add preprocessing apply action wiring and validation rendering in `tabletalk/playground/gui.py`
- [X] T016 [US2] Wire controller apply flow to rebuild active engine with updated preprocessing settings in `tabletalk/playground/controller.py`
- [X] T017 [US2] Ensure preprocessor values from runtime config are consistently used in engine construction in `tabletalk/recognition/engine.py`

**Checkpoint**: User Story 2 is independently functional.

---

## Phase 5: User Story 3 - Persist and Reload Preprocessing Settings (Priority: P3)

**Goal**: Save preprocessing settings to config and reload them on next session start.

**Independent Test**: Change preprocessing settings, save, restart playground, and verify saved values are loaded and used by default.

- [X] T018 [US3] Add preprocessing save action wiring and success/error feedback in `tabletalk/playground/gui.py`
- [X] T019 [US3] Implement controller save flow that persists validated preprocessing settings to config in `tabletalk/playground/controller.py`
- [X] T020 [US3] Load preprocessing settings into GUI controls on first tick/session init in `tabletalk/playground/gui.py`
- [X] T021 [US3] Ensure config persistence/readback behavior for preprocessing helpers in `tabletalk/playground/config.py`

**Checkpoint**: User Story 3 is independently functional.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Regression safety, documentation alignment, and end-to-end validation.

- [X] T022 [P] Update playground documentation for spectrum and preprocessing controls in `README.md`
- [X] T023 Validate quickstart end-to-end flow and record outcomes in `specs/001-audio-spectrum-config/quickstart.md`
- [X] T024 Run focused regression test pass and capture results in `specs/001-audio-spectrum-config/quickstart.md`

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 (Setup)**: No dependencies.
- **Phase 2 (Foundational)**: Depends on Phase 1 and blocks all user stories.
- **Phase 3 (US1)**: Depends on Phase 2.
- **Phase 4 (US2)**: Depends on Phase 2; can run after US1 if shared UI areas are coordinated.
- **Phase 5 (US3)**: Depends on Phase 2 and US2 preprocessing control flow.
- **Phase 6 (Polish)**: Depends on all targeted stories being complete.

### User Story Dependency Graph

- **US1 (P1)**: Independent after Foundational.
- **US2 (P2)**: Independent after Foundational, but integrates into the same GUI/controller areas as US1.
- **US3 (P3)**: Depends on US2 apply/edit flows to persist/reload the same settings.

Execution order: `US1 -> US2 -> US3` for lowest integration risk.

### Within-Story Order Rules

- Controller/state plumbing before GUI rendering for each story.
- Validation helpers before apply/save actions.
- Persistence implementation before reload-on-start wiring.

---

## Parallel Execution Examples

### User Story 1 (US1)

- Parallel option A:
- Task: `T010 [US1]` in `tabletalk/playground/gui.py`
- Task: `T008 [US1]` in `tabletalk/playground/controller.py`

### User Story 2 (US2)

- Parallel option A:
- Task: `T013 [US2]` in `tabletalk/playground/gui.py`
- Task: `T017 [US2]` in `tabletalk/recognition/engine.py`

### User Story 3 (US3)

- Parallel option A:
- Task: `T018 [US3]` in `tabletalk/playground/gui.py`
- Task: `T021 [US3]` in `tabletalk/playground/config.py`

---

## Implementation Strategy

### MVP First (US1)

1. Complete Phase 1 and Phase 2.
2. Complete Phase 3 (US1).
3. Validate US1 independent test criteria before moving on.

### Incremental Delivery

1. Deliver US1 spectrum visibility.
2. Add US2 live preprocessing tuning.
3. Add US3 persistence/reload.
4. Finish with Phase 6 polish and regression validation.

### Notes

- Tasks marked `[P]` are parallel-safe only when teammates avoid editing the same file simultaneously.
- Each user story phase is scoped to remain independently testable.
- All tasks follow the required checklist format with IDs, labels, and explicit file paths.
