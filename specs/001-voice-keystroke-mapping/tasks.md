---

description: "Task list for Project Structure Refactor"
---

# Tasks: Project Structure Refactor

**Input**: Design documents from `/specs/001-voice-keystroke-mapping/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**Tests**: No explicit test-first requirement in spec; tests are optional and omitted for this plan.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Project initialization and basic structure

- [x] T001 Create package directories and __init__.py files under C:\Users\clydez\source\repos\tabletalk\tabletalk\ (see plan structure)
- [x] T002 Add a thin application entrypoint in C:\Users\clydez\source\repos\tabletalk\tabletalk\app.py that wires config loading and CLI dispatch
- [x] T003 Add CLI module for runtime/playground selection in C:\Users\clydez\source\repos\tabletalk\tabletalk\cli.py

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core infrastructure that MUST be complete before ANY user story can be implemented

- [x] T004 Move and adapt config loading into C:\Users\clydez\source\repos\tabletalk\tabletalk\config\loader.py
- [x] T005 Move and adapt audio preprocessing into C:\Users\clydez\source\repos\tabletalk\tabletalk\audio\preprocessor.py
- [x] T006 Move and adapt recognition engine into C:\Users\clydez\source\repos\tabletalk\tabletalk\recognition\engine.py
- [x] T007 Move and adapt hum detection into C:\Users\clydez\source\repos\tabletalk\tabletalk\recognition\hum_detector.py
- [x] T008 Move and adapt routing modules into C:\Users\clydez\source\repos\tabletalk\tabletalk\routing\command_router.py
- [x] T009 [P] Move key sender into C:\Users\clydez\source\repos\tabletalk\tabletalk\routing\key_sender.py
- [x] T010 [P] Move window detection into C:\Users\clydez\source\repos\tabletalk\tabletalk\routing\window_detector.py
- [x] T011 Update imports across moved modules to the new package paths (tabletalk.*) in all moved files

**Checkpoint**: Foundation ready - user story implementation can now begin in parallel

---

## Phase 3: User Story 1 - Voice/Hum Triggers Table Actions (Priority: P1) ?? MVP

**Goal**: Keep voice/hum recognition and routing behavior intact after refactor.

**Independent Test**: Run the app and verify mapped voice commands and hums still trigger the intended actions.

### Implementation for User Story 1

- [x] T012 [US1] Update main runtime flow to use package entrypoint in C:\Users\clydez\source\repos\tabletalk\main.py
- [x] T013 [US1] Rewire command routing imports and usage in C:\Users\clydez\source\repos\tabletalk\tabletalk\routing\command_router.py
- [x] T014 [US1] Update recognition engine wiring to new config loader in C:\Users\clydez\source\repos\tabletalk\tabletalk\recognition\engine.py
- [x] T015 [US1] Update existing tests to new module paths in C:\Users\clydez\source\repos\tabletalk\tests\test_voice_engine.py

**Checkpoint**: User Story 1 complete and independently testable

---

## Phase 4: User Story 2 - Configure Mappings and Target Table (Priority: P2)

**Goal**: Preserve configuration behavior (voice commands and platform mappings) with new structure.

**Independent Test**: Change config.json values and verify behavior reflects changes when the app is run.

### Implementation for User Story 2

- [x] T016 [US2] Ensure config loader preserves current schema and paths in C:\Users\clydez\source\repos\tabletalk\tabletalk\config\loader.py
- [x] T017 [US2] Update any configuration references in runtime/playground wiring to use loader outputs in C:\Users\clydez\source\repos\tabletalk\tabletalk\app.py

**Checkpoint**: User Story 2 complete and independently testable

---

## Phase 5: User Story 3 - Prevent Unintended Actions (Priority: P3)

**Goal**: Preserve pause/resume behavior and safe routing in playground after refactor.

**Independent Test**: Run playground, pause listening, verify no actions occur, then resume and verify detection resumes.

### Implementation for User Story 3

- [x] T018 [US3] Move playground controller into C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\controller.py
- [x] T019 [US3] Move playground config helpers into C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\config.py
- [x] T020 [US3] Update playground imports to new package structure in C:\Users\clydez\source\repos\tabletalk\tabletalk\cli.py
- [x] T021 [US3] Ensure safe/no-op routing is preserved in C:\Users\clydez\source\repos\tabletalk\tabletalk\routing\command_router.py

**Checkpoint**: User Story 3 complete and independently testable

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Improvements that affect multiple user stories

- [x] T022 [P] Remove or deprecate old root-level modules after moves (audio_preprocessor.py, voice_engine.py, etc.) in C:\Users\clydez\source\repos\tabletalk\
- [x] T023 [P] Update README import/entrypoint references for new structure in C:\Users\clydez\source\repos\tabletalk\README.md
- [x] T024 [P] Validate quickstart after refactor in C:\Users\clydez\source\repos\tabletalk\specs\001-voice-keystroke-mapping\quickstart.md

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies - can start immediately
- **Foundational (Phase 2)**: Depends on Setup completion - BLOCKS all user stories
- **User Stories (Phase 3+)**: All depend on Foundational phase completion
  - User stories can then proceed in parallel (if staffed)
  - Or sequentially in priority order (P1 ? P2 ? P3)
- **Polish (Final Phase)**: Depends on all desired user stories being complete

### User Story Dependencies

- **User Story 1 (P1)**: Can start after Foundational (Phase 2) - No dependencies on other stories
- **User Story 2 (P2)**: Can start after Foundational (Phase 2) - Depends on config loader in Phase 2
- **User Story 3 (P3)**: Can start after Foundational (Phase 2) - Depends on routing and recognition modules in Phase 2

### Within Each User Story

- Move/rename modules before updating imports
- Update tests after module paths change
- Validate runtime entrypoints after wiring changes

### Parallel Opportunities

- Phase 2: T009 and T010 can run in parallel
- Phase 6: T022, T023, and T024 can run in parallel

---

## Parallel Example: User Story 1

```bash
Task: "Update main runtime flow to use package entrypoint in C:\\Users\\clydez\\source\\repos\\tabletalk\\main.py"
Task: "Update recognition engine wiring to new config loader in C:\\Users\\clydez\\source\\repos\\tabletalk\\tabletalk\\recognition\\engine.py"
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational
3. Complete Phase 3: User Story 1
4. **STOP and VALIDATE**: Test User Story 1 independently

### Incremental Delivery

1. Complete Setup + Foundational ? Foundation ready
2. Add User Story 1 ? Test independently ? MVP
3. Add User Story 2 ? Test independently
4. Add User Story 3 ? Test independently
5. Apply Polish items

---

## Notes

- [P] tasks = different files, no dependencies
- [Story] label maps task to specific user story for traceability
- Each user story should be independently completable and testable
- Avoid vague tasks and cross-story dependencies that break independence
