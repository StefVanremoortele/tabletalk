# Tasks: Playground Audio Monitoring GUI

**Input**: Design documents from `C:\Users\clydez\source\repos\tabletalk\specs\001-playground-audio-gui\`
**Prerequisites**: `C:\Users\clydez\source\repos\tabletalk\specs\001-playground-audio-gui\plan.md`, `C:\Users\clydez\source\repos\tabletalk\specs\001-playground-audio-gui\spec.md`, `C:\Users\clydez\source\repos\tabletalk\specs\001-playground-audio-gui\research.md`, `C:\Users\clydez\source\repos\tabletalk\specs\001-playground-audio-gui\data-model.md`, `C:\Users\clydez\source\repos\tabletalk\specs\001-playground-audio-gui\contracts\openapi.yaml`

**Tests**: No explicit TDD requirement was specified in the feature spec; tasks focus on implementation plus validation runs.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Every task includes an exact file path

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Prepare playground GUI module scaffolding and wiring points.

- [X] T001 Create GUI module package for playground monitoring in `C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\gui.py`
- [X] T002 [P] Add shared GUI constants for refresh cadence and feed limits in `C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\config.py`
- [X] T003 [P] Add playground GUI startup documentation in `C:\Users\clydez\source\repos\tabletalk\README.md`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Build shared runtime plumbing required by all stories.

**Critical**: User story phases begin only after this phase completes.

- [X] T004 Add `MonitoringSession` runtime state object and transitions in `C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\controller.py`
- [X] T005 [P] Implement shared event bus/update callback interface between recognizer/audio and GUI in `C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\controller.py`
- [X] T006 [P] Wire GUI launch option into playground entry flow in `C:\Users\clydez\source\repos\tabletalk\tabletalk\app.py`
- [X] T007 Add graceful missing-input/degraded-state signaling used by GUI and session status endpoint in `C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\controller.py`

**Checkpoint**: Shared monitoring state and GUI wiring are ready for independent story delivery.

---

## Phase 3: User Story 1 - Monitor Live Audio Health (Priority: P1)

**Goal**: Show live humming gauge and microphone level meter with at least 1 Hz updates.

**Independent Test**: Run playground, change ambient hum and mic loudness, and verify both indicators update within one second.

- [X] T008 [P] [US1] Add hum and microphone reading data structures in `C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\gui.py`
- [X] T009 [US1] Implement hum gauge rendering and update loop in `C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\gui.py`
- [X] T010 [US1] Implement microphone level meter rendering and update loop in `C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\gui.py`
- [X] T011 [US1] Connect controller audio metrics stream to GUI meter update handlers in `C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\controller.py`
- [X] T012 [US1] Expose session and metric read models aligned with `/playground/session`, `/playground/metrics/hum`, and `/playground/metrics/microphone` contract in `C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\controller.py`

**Checkpoint**: US1 is independently functional and demonstrates real-time audio health visibility.

---

## Phase 4: User Story 2 - Review Captured Words (Priority: P2)

**Goal**: Provide chronological feed of captured words from recognition output.

**Independent Test**: Speak phrases and verify recognized words append in order and remain visible.

- [X] T013 [P] [US2] Add `CapturedWordEntry` buffering model with sequence ordering in `C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\gui.py`
- [X] T014 [US2] Implement captured-words feed UI component and append behavior in `C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\gui.py`
- [X] T015 [US2] Wire recognition finalized-word events into feed buffer updates in `C:\Users\clydez\source\repos\tabletalk\tabletalk\recognition\engine.py`
- [X] T016 [US2] Connect controller word stream to GUI feed renderer with chronological guarantees in `C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\controller.py`
- [X] T017 [US2] Expose captured-word list aligned with `/playground/captured-words` contract in `C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\controller.py`

**Checkpoint**: US2 is independently functional and shows captured words in chronological order.

---

## Phase 5: User Story 3 - Keep Diagnostics Readable During Use (Priority: P3)

**Goal**: Keep UI responsive and readable during long-running and degraded-input sessions.

**Independent Test**: Run a 10-minute session with variable input and temporary input loss; verify no freeze and clear degraded indication.

- [X] T018 [P] [US3] Implement feed retention cap (latest 200 entries) and trim behavior in `C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\gui.py`
- [X] T019 [US3] Add missing-input visual state and recovery messaging in `C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\gui.py`
- [X] T020 [US3] Implement lightweight meter smoothing/readability logic in `C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\gui.py`
- [X] T021 [US3] Add session status update path aligned with `/playground/session/status` contract in `C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\controller.py`
- [X] T022 [US3] Add runtime responsiveness safeguards for >=10-minute sessions in `C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\controller.py`

**Checkpoint**: US3 is independently functional with stable readability and resilience.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Validate integrated behavior and finalize documentation.

- [X] T023 [P] Run full test suite and capture results for this feature in `C:\Users\clydez\source\repos\tabletalk\specs\001-playground-audio-gui\quickstart.md`
- [X] T024 [P] Run lint checks and record any blockers/workarounds in `C:\Users\clydez\source\repos\tabletalk\specs\001-playground-audio-gui\quickstart.md`
- [X] T025 Execute end-to-end playground GUI validation scenarios and record outcomes in `C:\Users\clydez\source\repos\tabletalk\specs\001-playground-audio-gui\quickstart.md`
- [X] T026 Update implementation notes and usage guidance for the finalized GUI behavior in `C:\Users\clydez\source\repos\tabletalk\README.md`

---

## Dependencies & Execution Order

### Phase Dependencies

- Phase 1 (Setup): no dependencies.
- Phase 2 (Foundational): depends on Phase 1; blocks all story work.
- Phase 3 (US1): depends on Phase 2; delivers MVP.
- Phase 4 (US2): depends on Phase 2; can start after US1 or in parallel if capacity allows.
- Phase 5 (US3): depends on Phase 2; can start after US1 baseline metrics/feed are available.
- Phase 6 (Polish): depends on completion of selected user stories.

### User Story Dependencies

- US1 (P1): no dependency on other stories once foundational phase is complete.
- US2 (P2): depends on shared controller stream from Phase 2; does not require US3.
- US3 (P3): depends on shared session and feed behavior from Phase 2 and integrates with US1/US2 surfaces.

### Within Each User Story

- Data structures before UI binding.
- UI rendering before controller wiring completion checks.
- Contract-aligned exposure tasks after core story behavior exists.

---

## Parallel Execution Examples

### User Story 1

```text
Run in parallel:
- T008 [US1] in C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\gui.py
- T012 [US1] in C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\controller.py
```

### User Story 2

```text
Run in parallel:
- T013 [US2] in C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\gui.py
- T015 [US2] in C:\Users\clydez\source\repos\tabletalk\tabletalk\recognition\engine.py
```

### User Story 3

```text
Run in parallel:
- T018 [US3] in C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\gui.py
- T021 [US3] in C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\controller.py
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1 and Phase 2.
2. Complete Phase 3 (US1).
3. Validate US1 independent test before expanding scope.

### Incremental Delivery

1. Deliver US1 for immediate operator value.
2. Add US2 for recognition observability.
3. Add US3 for long-session stability and readability.
4. Finish with Phase 6 validation and docs.

### Parallel Team Strategy

1. One engineer handles GUI rendering tasks in `tabletalk/playground/gui.py`.
2. One engineer handles controller and recognition stream tasks in `tabletalk/playground/controller.py` and `tabletalk/recognition/engine.py`.
3. Rejoin for integrated validation in Phase 6.

---

## Notes

- Tasks are written to be directly executable with explicit file targets.
- `[P]` tasks are parallel-safe by file separation or non-overlapping concerns.
- MVP scope is Phase 3 (US1) after setup/foundational completion.
