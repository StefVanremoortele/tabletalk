# Tasks: Playground Feed and Pause Reliability

**Input**: Design documents from `C:\Users\clydez\source\repos\tabletalk\specs\001-fix-feed-pause\`
**Prerequisites**: `C:\Users\clydez\source\repos\tabletalk\specs\001-fix-feed-pause\plan.md`, `C:\Users\clydez\source\repos\tabletalk\specs\001-fix-feed-pause\spec.md`, `C:\Users\clydez\source\repos\tabletalk\specs\001-fix-feed-pause\research.md`, `C:\Users\clydez\source\repos\tabletalk\specs\001-fix-feed-pause\data-model.md`, `C:\Users\clydez\source\repos\tabletalk\specs\001-fix-feed-pause\contracts\openapi.yaml`

**Tests**: Feature spec did not explicitly require TDD, so tasks focus on implementation plus validation runs.

**Organization**: Tasks are grouped by user story to support independent implementation and testing.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependency conflicts)
- **[Story]**: User story label (`US1`, `US2`, `US3`) for story-phase tasks
- All tasks include exact file paths

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Prepare baseline files and runtime constants for feed/pause reliability work.

- [X] T001 Review and align playground monitor defaults for feed idempotency in `C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\config.py`
- [X] T002 [P] Add/update feature notes for feed-once and pause expectations in `C:\Users\clydez\source\repos\tabletalk\README.md`
- [X] T003 [P] Prepare validation checklist section for this feature in `C:\Users\clydez\source\repos\tabletalk\specs\001-fix-feed-pause\quickstart.md`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Implement shared session state and event de-dup foundations required by all user stories.

**CRITICAL**: No user story phase starts before this phase completes.

- [X] T004 Add strict session pause/listening state transitions in `C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\controller.py`
- [X] T005 [P] Add recognition event identity tracking/de-dup cache in `C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\controller.py`
- [X] T006 [P] Ensure recognizer emits stable event metadata for feed processing in `C:\Users\clydez\source\repos\tabletalk\tabletalk\recognition\engine.py`
- [X] T007 Add contract-aligned session/feed read helpers for verification in `C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\controller.py`

**Checkpoint**: Shared pause state and event de-dup infrastructure is ready.

---

## Phase 3: User Story 1 - Capture Words Once (Priority: P1)

**Goal**: Each captured input is rendered once; refreshes without new events do not duplicate feed entries.

**Independent Test**: Speak a short phrase once, verify each token appears once, then wait through refreshes and verify entry count does not increase.

- [X] T008 [P] [US1] Implement one-time feed append path keyed to new event identity in `C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\controller.py`
- [X] T009 [US1] Update GUI feed rendering to consume appended entries without replaying old entries in `C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\gui.py`
- [X] T010 [US1] Enforce chronological ordering for rendered feed entries in `C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\gui.py`
- [X] T011 [US1] Align feed endpoint behavior with `/playground/feed` contract semantics in `C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\controller.py`
- [X] T012 [US1] Add regression integration coverage for duplicate-free feed refresh in `C:\Users\clydez\source\repos\tabletalk\tests\integration\test_playground_feed_dedup.py`

**Checkpoint**: US1 is independently functional with duplicate-free feed behavior.

---

## Phase 4: User Story 2 - Pause Stops Capture Updates (Priority: P1)

**Goal**: Pause reliably suppresses recognition-driven feed additions; resume restores capture updates.

**Independent Test**: Pause, speak phrases, verify no new entries; resume and verify only new post-resume entries appear.

- [X] T013 [P] [US2] Implement hard gating of feed write operations while paused in `C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\controller.py`
- [X] T014 [US2] Ensure pause/resume buttons call and reflect correct session transitions in `C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\gui.py`
- [X] T015 [US2] Update pause/resume command path consistency across controller and CLI in `C:\Users\clydez\source\repos\tabletalk\tabletalk\cli.py`
- [X] T016 [US2] Align pause/resume behavior with `/playground/session/pause` and `/playground/session/resume` contracts in `C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\controller.py`
- [X] T017 [US2] Add regression integration coverage for pause-suppressed feed updates in `C:\Users\clydez\source\repos\tabletalk\tests\integration\test_playground_pause_feed_gate.py`

**Checkpoint**: US2 is independently functional and pause behavior is deterministic.

---

## Phase 5: User Story 3 - Stable Diagnostic Session Behavior (Priority: P2)

**Goal**: Keep feed and pause behavior stable across repeated pause/resume cycles.

**Independent Test**: Run multi-minute pause/resume cycles and verify no stale replay, no duplication, and consistent state.

- [X] T018 [P] [US3] Prevent stale buffered recognition replay after resume in `C:\Users\clydez\source\repos\tabletalk\tabletalk\recognition\engine.py`
- [X] T019 [US3] Implement repeated-cycle state consistency safeguards in `C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\controller.py`
- [X] T020 [US3] Improve visible paused/listening indicator stability in `C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\gui.py`
- [X] T021 [US3] Enforce bounded chronological feed behavior across long sessions in `C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\gui.py`
- [X] T022 [US3] Add regression integration coverage for repeated pause/resume cycles in `C:\Users\clydez\source\repos\tabletalk\tests\integration\test_playground_pause_resume_stability.py`

**Checkpoint**: US3 is independently functional with stable long-session behavior.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Validate end-to-end behavior and finalize docs.

- [X] T023 [P] Run full automated tests and record output in `C:\Users\clydez\source\repos\tabletalk\specs\001-fix-feed-pause\quickstart.md`
- [X] T024 [P] Run lint checks and record blockers/workarounds in `C:\Users\clydez\source\repos\tabletalk\specs\001-fix-feed-pause\quickstart.md`
- [X] T025 Execute manual quickstart scenarios and record pass/fail observations in `C:\Users\clydez\source\repos\tabletalk\specs\001-fix-feed-pause\quickstart.md`
- [X] T026 Update final usage and behavior notes for this fix in `C:\Users\clydez\source\repos\tabletalk\README.md`

---

## Dependencies & Execution Order

### Phase Dependencies

- Phase 1 (Setup): no dependencies.
- Phase 2 (Foundational): depends on Phase 1; blocks all user stories.
- Phase 3 (US1): depends on Phase 2.
- Phase 4 (US2): depends on Phase 2 and can run after or alongside US1 if staffing allows.
- Phase 5 (US3): depends on Phase 2 and integrates with US1/US2 behavior.
- Phase 6 (Polish): depends on completed target user stories.

### User Story Dependencies

- US1: independent once foundational state/event tracking exists.
- US2: independent once foundational state transitions exist.
- US3: depends on baseline feed and pause behavior from US1/US2.

### Within Each User Story

- Event/state handling before UI wiring checks.
- UI behavior updates before integration validation tasks.
- Contract alignment after story behavior is implemented.

---

## Parallel Execution Examples

### User Story 1

```text
Run in parallel:
- T008 [US1] in C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\controller.py
- T012 [US1] in C:\Users\clydez\source\repos\tabletalk\tests\integration\test_playground_feed_dedup.py
```

### User Story 2

```text
Run in parallel:
- T013 [US2] in C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\controller.py
- T014 [US2] in C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\gui.py
```

### User Story 3

```text
Run in parallel:
- T018 [US3] in C:\Users\clydez\source\repos\tabletalk\tabletalk\recognition\engine.py
- T020 [US3] in C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\gui.py
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1 and Phase 2.
2. Complete Phase 3 (US1).
3. Validate US1 independently before expanding scope.

### Incremental Delivery

1. Deliver US1 duplicate-free feed behavior.
2. Deliver US2 reliable pause gating.
3. Deliver US3 long-session stability.
4. Complete cross-cutting validation/documentation in Phase 6.

### Parallel Team Strategy

1. One engineer handles controller/event pipeline tasks.
2. One engineer handles GUI state/render tasks.
3. Validation and docs are completed jointly in Polish phase.

---

## Notes

- `[P]` tasks target different files or non-conflicting work areas.
- Each user story phase is independently testable by its listed test criteria.
- MVP scope is US1 after setup/foundational completion.
