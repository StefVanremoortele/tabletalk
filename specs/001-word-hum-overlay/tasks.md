# Tasks: Real-Time Speech Overlay Bubble

**Input**: Design documents from `C:/Users/clydez/source/repos/tabletalk/specs/001-word-hum-overlay/`
**Prerequisites**: `plan.md`, `spec.md`, `research.md`, `data-model.md`, `contracts/overlay-bubble.openapi.yaml`

**Tests**: Include automated tests for contract and integration behavior because timing/replacement behavior is regression-prone and explicitly covered in design docs.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Prepare module and test skeletons for overlay feature work.

- [X] T001 Create overlay package scaffold in `tabletalk/ui/__init__.py`
- [X] T002 [P] Create overlay runtime module skeleton in `tabletalk/ui/overlay.py`
- [X] T003 [P] Create contract test file scaffold in `tests/contract/test_overlay_bubble_contract.py`
- [X] T004 [P] Create integration test file scaffold in `tests/integration/test_overlay_bubble_behavior.py`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Establish shared overlay event/state plumbing before any story-specific behavior.

**CRITICAL**: No user story implementation starts before this phase is complete.

- [X] T005 Implement `OverlayEvent`, `OverlayDisplayState`, and timing dataclasses in `tabletalk/ui/overlay.py`
- [X] T006 Implement thread-safe overlay event ingestion API (`publish_event`) in `tabletalk/ui/overlay.py`
- [X] T007 Implement overlay lifecycle tick engine (`visible_hold`, `fading`, `hidden`) in `tabletalk/ui/overlay.py`
- [X] T008 Wire overlay lifecycle start/stop hooks into runtime entrypoints in `tabletalk/app.py`
- [X] T009 Add shared fake-time/fake-render helpers for deterministic timing tests in `tests/helpers/fake_overlay_runtime.py`

**Checkpoint**: Overlay foundation is ready for user story slices.

---

## Phase 3: User Story 1 - Instant Audio Feedback (Priority: P1) MVP

**Goal**: Show top-center bubble with latest recognized word or `hum`.

**Independent Test**: Trigger one recognized word and one hum event and confirm each appears in one top-center bubble.

### Tests for User Story 1

- [X] T010 [P] [US1] Add contract test for `/overlay/events` accepted payload and state shape in `tests/contract/test_overlay_bubble_contract.py`
- [X] T011 [P] [US1] Add integration test for word event rendering to overlay text in `tests/integration/test_overlay_bubble_behavior.py`
- [X] T012 [P] [US1] Add integration test for hum event rendering to `hum` text in `tests/integration/test_overlay_bubble_behavior.py`

### Implementation for User Story 1

- [X] T013 [US1] Implement top-center bubble window creation and placement in `tabletalk/ui/overlay.py`
- [X] T014 [US1] Implement text normalization for word/hum events in `tabletalk/ui/overlay.py`
- [X] T015 [US1] Publish recognized-word events from recognition callbacks to overlay in `tabletalk/recognition/engine.py`
- [X] T016 [US1] Publish hum detection events to overlay in `tabletalk/recognition/engine.py`
- [X] T017 [US1] Initialize and connect overlay presenter in app runtime wiring in `tabletalk/app.py`

**Checkpoint**: US1 is independently functional and testable.

---

## Phase 4: User Story 2 - Replace Active Bubble Content (Priority: P2)

**Goal**: Replace active bubble text immediately when a newer event arrives.

**Independent Test**: Trigger two different events within active display/fade period and confirm only the newest text is shown.

### Tests for User Story 2

- [X] T018 [P] [US2] Add contract test for replacement semantics with increasing sequence/order in `tests/contract/test_overlay_bubble_contract.py`
- [X] T019 [P] [US2] Add integration test for replacement during visible hold in `tests/integration/test_overlay_bubble_behavior.py`
- [X] T020 [P] [US2] Add integration test for replacement during fade restoring full readability in `tests/integration/test_overlay_bubble_behavior.py`

### Implementation for User Story 2

- [X] T021 [US2] Implement latest-event-wins replacement logic and sequence guards in `tabletalk/ui/overlay.py`
- [X] T022 [US2] Reset hold/fade timing window on replacement events in `tabletalk/ui/overlay.py`
- [X] T023 [US2] Ensure single-bubble invariant under rapid bursts in `tabletalk/ui/overlay.py`

**Checkpoint**: US2 is independently functional and testable.

---

## Phase 5: User Story 3 - Short-Lived Non-Intrusive Display (Priority: P3)

**Goal**: Keep event visible for 0.5 seconds, then fade to hidden with no stale idle text.

**Independent Test**: Trigger one event and verify 0.5-second hold, fade-out, and hidden idle state.

### Tests for User Story 3

- [X] T024 [P] [US3] Add contract test for overlay state transitions (`visible_hold` to `fading` to `hidden`) in `tests/contract/test_overlay_bubble_contract.py`
- [X] T025 [P] [US3] Add integration test for 0.5-second hold timing tolerance in `tests/integration/test_overlay_bubble_behavior.py`
- [X] T026 [P] [US3] Add integration test for fade completion and idle hidden behavior in `tests/integration/test_overlay_bubble_behavior.py`

### Implementation for User Story 3

- [X] T027 [US3] Implement fixed 0.5-second hold scheduling per accepted event in `tabletalk/ui/overlay.py`
- [X] T028 [US3] Implement fade interpolation and final hide transition in `tabletalk/ui/overlay.py`
- [X] T029 [US3] Prevent stale text persistence on idle/pause/stop transitions in `tabletalk/ui/overlay.py`
- [X] T030 [US3] Invoke overlay hide/reset on application shutdown paths in `tabletalk/app.py`

**Checkpoint**: US3 is independently functional and testable.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Final validation, documentation, and regression hardening across stories.

- [X] T031 [P] Document overlay behavior and troubleshooting in `README.md`
- [X] T032 Run full regression command and capture expected scope in `specs/001-word-hum-overlay/quickstart.md`
- [X] T033 [P] Refine log/diagnostic messages for overlay event lifecycle in `tabletalk/ui/overlay.py`

---

## Dependencies & Execution Order

### Phase Dependencies

- Phase 1 -> Phase 2 -> Phase 3/4/5 -> Phase 6
- User stories may run in priority order (P1 -> P2 -> P3) for incremental delivery.
- User stories can run in parallel after Phase 2 if staffing permits.

### User Story Dependencies

- **US1 (P1)**: Depends on foundational overlay runtime (Phase 2), no dependency on other user stories.
- **US2 (P2)**: Depends on foundational runtime and US1 event publishing path.
- **US3 (P3)**: Depends on foundational runtime and may reuse US1/US2 lifecycle code but remains independently testable.

### Dependency Graph

- `US1 -> US2 -> US3` for single-developer sequential flow.
- `US1`, `US2`, and `US3` can branch after Phase 2 with merge coordination on `tabletalk/ui/overlay.py`.

---

## Parallel Execution Examples

### User Story 1

- Run T010 and T011 in parallel, then T012 in parallel with T013.
- Run T015 and T016 in parallel after T014 is complete.

### User Story 2

- Run T018, T019, and T020 in parallel.
- Run T021 first, then run T022 and T023 in parallel.

### User Story 3

- Run T024, T025, and T026 in parallel.
- Run T027 first, then run T028 and T029 in parallel.

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1 (Setup).
2. Complete Phase 2 (Foundational).
3. Complete Phase 3 (US1).
4. Validate US1 independently before expanding scope.

### Incremental Delivery

1. Deliver US1 for immediate value (word/hum visibility).
2. Deliver US2 for correctness under overlapping events.
3. Deliver US3 for polished timing/fade lifecycle.
4. Finish with Phase 6 polish and regression pass.

### Validation Notes

- Each user story has explicit independent test criteria.
- Every task line follows required checklist format: checkbox, ID, optional `[P]`, required `[USx]` for story-phase tasks, and explicit file path.
