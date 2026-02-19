---

description: "Task list for Voice Keystroke Mapping and legacy shim cleanup"
---

# Tasks: Voice Keystroke Mapping

**Input**: Design documents from `C:\Users\clydez\source\repos\tabletalk\specs\001-voice-keystroke-mapping\`  
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/openapi.yaml, quickstart.md

**Tests**: Include story-level contract/integration tests because spec defines mandatory independent test criteria for each user story.

**Organization**: Tasks are grouped by user story so each story can be implemented and validated independently.

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Prepare test scaffolding and cleanup tracking inputs.

- [X] T001 Create contract test package marker in `C:\Users\clydez\source\repos\tabletalk\tests\contract\__init__.py`
- [X] T002 Create integration test package marker in `C:\Users\clydez\source\repos\tabletalk\tests\integration\__init__.py`
- [X] T003 [P] Add cleanup tracking checklist in `C:\Users\clydez\source\repos\tabletalk\specs\001-voice-keystroke-mapping\legacy-shim-cleanup.md`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core behavior and validation primitives required by all stories.

- [X] T004 Implement legacy import audit script in `C:\Users\clydez\source\repos\tabletalk\scripts\find_legacy_imports.ps1`
- [X] T005 [P] Add shared test fixtures for config/session setup in `C:\Users\clydez\source\repos\tabletalk\tests\conftest.py`
- [X] T006 [P] Add test helper for dispatch capture in `C:\Users\clydez\source\repos\tabletalk\tests\helpers\fake_dispatch.py`
- [X] T007 Implement strict config schema validation for mappings and hum settings in `C:\Users\clydez\source\repos\tabletalk\tabletalk\config\loader.py`
- [X] T008 Implement selected-window availability guard before dispatch in `C:\Users\clydez\source\repos\tabletalk\tabletalk\routing\command_router.py`
- [X] T009 Implement structured command feedback emission hook in `C:\Users\clydez\source\repos\tabletalk\tabletalk\app.py`

**Checkpoint**: Foundation complete, user stories can proceed.

---

## Phase 3: User Story 1 - Voice/Hum Triggers Table Actions (Priority: P1)

**Goal**: Mapped voice and hum inputs trigger intended keystrokes on selected table.

**Independent Test**: Speak mapped phrase or mapped hum and verify selected target window receives intended keystroke.

### Tests for User Story 1

- [X] T010 [P] [US1] Add contract test for `/recognitions` dispatch response in `C:\Users\clydez\source\repos\tabletalk\tests\contract\test_recognitions_contract.py`
- [X] T011 [P] [US1] Add integration test for mapped voice command dispatch in `C:\Users\clydez\source\repos\tabletalk\tests\integration\test_us1_voice_dispatch.py`
- [X] T012 [P] [US1] Add integration test for mapped hum dispatch in `C:\Users\clydez\source\repos\tabletalk\tests\integration\test_us1_hum_dispatch.py`

### Implementation for User Story 1

- [X] T013 [US1] Implement voice phrase to action matching pipeline in `C:\Users\clydez\source\repos\tabletalk\tabletalk\recognition\engine.py`
- [X] T014 [US1] Implement hum trigger evaluation and action handoff in `C:\Users\clydez\source\repos\tabletalk\tabletalk\recognition\hum_detector.py`
- [X] T015 [US1] Implement dispatch result with latency measurement in `C:\Users\clydez\source\repos\tabletalk\tabletalk\routing\command_router.py`
- [X] T016 [US1] Surface recognized-command feedback in runtime output in `C:\Users\clydez\source\repos\tabletalk\tabletalk\app.py`

**Checkpoint**: US1 is independently functional and testable.

---

## Phase 4: User Story 2 - Configure Mappings and Target Table (Priority: P2)

**Goal**: User can configure mappings and select target table, and routing respects selection.

**Independent Test**: Update mappings and selected window, then verify commands route only to that window.

### Tests for User Story 2

- [X] T017 [P] [US2] Add contract test for `/windows` and `/target-window` semantics in `C:\Users\clydez\source\repos\tabletalk\tests\contract\test_target_window_contract.py`
- [X] T018 [P] [US2] Add integration test for mapping persistence in `C:\Users\clydez\source\repos\tabletalk\tests\integration\test_us2_mapping_persistence.py`
- [X] T019 [P] [US2] Add integration test for selected-window-only routing in `C:\Users\clydez\source\repos\tabletalk\tests\integration\test_us2_selected_window_routing.py`

### Implementation for User Story 2

- [X] T020 [US2] Implement mapping persistence and normalization updates in `C:\Users\clydez\source\repos\tabletalk\tabletalk\config\loader.py`
- [X] T021 [US2] Implement target window selection lifecycle handling in `C:\Users\clydez\source\repos\tabletalk\tabletalk\routing\window_detector.py`
- [X] T022 [US2] Enforce command routing exclusively to selected target in `C:\Users\clydez\source\repos\tabletalk\tabletalk\routing\command_router.py`
- [X] T023 [US2] Document mapping and target-window configuration workflow in `C:\Users\clydez\source\repos\tabletalk\README.md`

**Checkpoint**: US2 is independently functional and testable.

---

## Phase 5: User Story 3 - Prevent Unintended Actions (Priority: P3)

**Goal**: Paused listening and unmapped/noise input never trigger keystrokes.

**Independent Test**: Pause listening then verify no dispatch, resume and verify mapped input works; verify unmapped input is ignored.

### Tests for User Story 3

- [X] T024 [P] [US3] Add contract test for `/listening` pause/resume behavior in `C:\Users\clydez\source\repos\tabletalk\tests\contract\test_listening_contract.py`
- [X] T025 [P] [US3] Add integration test for pause suppressing dispatch in `C:\Users\clydez\source\repos\tabletalk\tests\integration\test_us3_pause_suppression.py`
- [X] T026 [P] [US3] Add integration test for unmapped input ignore behavior in `C:\Users\clydez\source\repos\tabletalk\tests\integration\test_us3_unmapped_ignore.py`

### Implementation for User Story 3

- [X] T027 [US3] Implement listening state transitions for pause/resume in `C:\Users\clydez\source\repos\tabletalk\tabletalk\recognition\engine.py`
- [X] T028 [US3] Implement ignored-event path for unmapped recognition results in `C:\Users\clydez\source\repos\tabletalk\tabletalk\routing\command_router.py`
- [X] T029 [US3] Add pause/resume and ignored-input feedback in `C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\controller.py`

**Checkpoint**: US3 is independently functional and testable.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Complete cleanup and full regression validation.

- [X] T030 [P] Remove legacy shim modules `C:\Users\clydez\source\repos\tabletalk\audio_preprocessor.py`, `C:\Users\clydez\source\repos\tabletalk\command_router.py`, `C:\Users\clydez\source\repos\tabletalk\hum_detector.py`, `C:\Users\clydez\source\repos\tabletalk\key_sender.py`, `C:\Users\clydez\source\repos\tabletalk\playground.py`, `C:\Users\clydez\source\repos\tabletalk\playground_config.py`, `C:\Users\clydez\source\repos\tabletalk\voice_engine.py`, `C:\Users\clydez\source\repos\tabletalk\window_detector.py`
- [X] T031 [P] Update shim cleanup guidance after deletion in `C:\Users\clydez\source\repos\tabletalk\docs\legacy-shims.md`
- [X] T032 [P] Add regression test ensuring no legacy root imports remain in `C:\Users\clydez\source\repos\tabletalk\tests\integration\test_no_legacy_imports.py`
- [X] T033 Run validation commands and capture results in `C:\Users\clydez\source\repos\tabletalk\specs\001-voice-keystroke-mapping\quickstart.md`

---

## Dependencies & Execution Order

### Phase Dependencies

- Phase 1 -> Phase 2 -> Phase 3/4/5 -> Phase 6
- Phase 2 blocks all user stories.
- After Phase 2, US1, US2, and US3 can run in parallel, but recommended order is P1 -> P2 -> P3.

### User Story Dependencies

- US1: Depends only on Phase 2.
- US2: Depends only on Phase 2.
- US3: Depends only on Phase 2.

### Dependency Graph

- Foundational: T001-T009
- US1: T010-T016
- US2: T017-T023
- US3: T024-T029
- Polish: T030-T033

---

## Parallel Execution Examples

### User Story 1

- Run in parallel: T010, T011, T012
- Run in parallel after tests are in place: T013, T014

### User Story 2

- Run in parallel: T017, T018, T019
- Run in parallel after tests are in place: T020, T021

### User Story 3

- Run in parallel: T024, T025, T026
- Run in parallel after tests are in place: T027, T029

---

## Implementation Strategy

### MVP First (User Story 1)

1. Complete Phase 1 and Phase 2.
2. Complete US1 tasks (T010-T016).
3. Validate US1 independent test criteria before starting US2/US3.

### Incremental Delivery

1. Deliver US1 (core hands-free triggering).
2. Deliver US2 (configuration and table targeting).
3. Deliver US3 (safety and unintended-action prevention).
4. Finish polish tasks for shim cleanup and regression validation.