# Tasks: Playground Hum Trigger Visibility and Threshold Controls

**Input**: Design documents from `C:\Users\clydez\source\repos\tabletalk\specs\001-humming-indicator-controls\`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/, quickstart.md

**Tests**: Include integration and contract tests because the design docs define test strategy and independent verification criteria for each story.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Establish feature scaffolding and verification inputs.

- [X] T001 Create feature task scaffold and section headers in `C:\Users\clydez\source\repos\tabletalk\specs\001-humming-indicator-controls\tasks.md`
- [X] T002 [P] Add hum-control fixture payloads for testing in `C:\Users\clydez\source\repos\tabletalk\tests\helpers\hum_config_fixtures.py`
- [X] T003 [P] Add feature contract baseline assertions for required hum fields in `C:\Users\clydez\source\repos\tabletalk\tests\contract\test_playground_hum_controls_contract.py`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Core shared behavior required before user story implementation.

**Critical**: No user story work can begin until this phase is complete.

- [X] T004 Implement typed hum settings snapshot and validation error structures in `C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\config.py`
- [X] T005 Add reusable hum settings validator (`min_duration <= max_duration`, `rms_threshold <= rms_max`) in `C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\config.py`
- [X] T006 Implement controller-facing hum trigger state model and getter in `C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\controller.py`
- [X] T007 [P] Add contract-level schema checks for hum state and validation payloads in `C:\Users\clydez\source\repos\tabletalk\tests\contract\test_playground_hum_controls_contract.py`
- [X] T008 Add foundational integration test coverage for controller hum-state payload shape in `C:\Users\clydez\source\repos\tabletalk\tests\integration\test_playground_hum_state_contract.py`

**Checkpoint**: Foundation ready; user stories can now be implemented independently.

---

## Phase 3: User Story 1 - See Hum Trigger State Clearly (Priority: P1)

**Goal**: Provide a clearly visible indicator that shows when humming would trigger action behavior in main mode.

**Independent Test**: Run playground with hum enabled, produce qualifying and non-qualifying hum events, and verify indicator state/action reflects trigger outcomes.

- [X] T009 [P] [US1] Add integration tests for triggered, listening-no-trigger, inactive, and degraded indicator states in `C:\Users\clydez\source\repos\tabletalk\tests\integration\test_playground_hum_indicator_states.py`
- [X] T010 [US1] Extend hum callback handling to persist latest trigger outcome/action metadata in `C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\controller.py`
- [X] T011 [US1] Add cooldown-suppressed state tracking in controller hum-state updates in `C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\controller.py`
- [X] T012 [P] [US1] Add dedicated high-visibility hum trigger indicator widgets and state styles in `C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\gui.py`
- [X] T013 [US1] Bind GUI refresh loop to render controller hum trigger state and last action label in `C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\gui.py`
- [X] T014 [US1] Add integration assertion for action label rendering from hum-trigger events in `C:\Users\clydez\source\repos\tabletalk\tests\integration\test_playground_hum_indicator_states.py`

**Checkpoint**: User Story 1 is independently functional and testable.

---

## Phase 4: User Story 2 - Configure All Hum Detector Parameters (Priority: P2)

**Goal**: Expose and apply/save every `settings.hum_detector` parameter directly in playground UI.

**Independent Test**: Edit every hum setting field in UI, apply changes in-session, save to config, restart playground, and confirm persistence.

- [X] T015 [P] [US2] Add integration test for full-field hum settings form coverage (`enabled`, `action`, `min_duration`, `max_duration`, `cooldown`, `rms_threshold`, `rms_max`, `debug`) in `C:\Users\clydez\source\repos\tabletalk\tests\integration\test_playground_hum_settings_controls.py`
- [X] T016 [US2] Implement controller get/update methods for complete hum settings surface in `C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\controller.py`
- [X] T017 [P] [US2] Add GUI hum settings panel with editable controls for all required fields in `C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\gui.py`
- [X] T018 [US2] Wire Apply action to update runtime engine settings without full app restart in `C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\controller.py`
- [X] T019 [US2] Wire Save action to persist updated hum settings in `C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\config.py`
- [X] T020 [US2] Add persistence regression test for save/restart/load of all hum settings in `C:\Users\clydez\source\repos\tabletalk\tests\integration\test_playground_hum_settings_controls.py`

**Checkpoint**: User Story 2 is independently functional and testable.

---

## Phase 5: User Story 3 - Prevent Invalid Threshold Combinations (Priority: P3)

**Goal**: Block invalid threshold combinations with clear corrective feedback during apply/save.

**Independent Test**: Attempt apply/save with invalid duration and RMS orderings, confirm block + error messages, correct values, and confirm success.

- [X] T021 [P] [US3] Add integration tests for apply/save rejection and recovery for invalid threshold combinations in `C:\Users\clydez\source\repos\tabletalk\tests\integration\test_playground_hum_settings_validation.py`
- [X] T022 [US3] Extend controller apply/save pathways to return structured validation results with blocking errors in `C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\controller.py`
- [X] T023 [P] [US3] Add inline validation error rendering near hum threshold controls in `C:\Users\clydez\source\repos\tabletalk\tabletalk\playground\gui.py`
- [X] T024 [US3] Ensure validation behavior remains consistent with config loader constraints in `C:\Users\clydez\source\repos\tabletalk\tabletalk\config\loader.py`
- [X] T025 [US3] Add contract checks for validation error payload fields and source (`apply`/`save`) in `C:\Users\clydez\source\repos\tabletalk\tests\contract\test_playground_hum_controls_contract.py`

**Checkpoint**: User Story 3 is independently functional and testable.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Cross-story hardening and final verification.

- [X] T026 [P] Update playground operator documentation for new hum indicator and settings controls in `C:\Users\clydez\source\repos\tabletalk\README.md`
- [X] T027 Run quickstart verification pass and record outcomes in `C:\Users\clydez\source\repos\tabletalk\specs\001-humming-indicator-controls\quickstart.md`
- [X] T028 [P] Add regression test ensuring existing captured words/audio meters remain unaffected in `C:\Users\clydez\source\repos\tabletalk\tests\integration\test_playground_existing_monitoring_regression.py`
- [X] T029 Run full targeted test suite for this feature scope in `C:\Users\clydez\source\repos\tabletalk\tests\contract\` and `C:\Users\clydez\source\repos\tabletalk\tests\integration\`

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1 (Setup)**: No dependencies.
- **Phase 2 (Foundational)**: Depends on Phase 1 completion; blocks all user stories.
- **Phase 3 (US1)**: Depends on Phase 2 completion.
- **Phase 4 (US2)**: Depends on Phase 2 completion; can run independently of US1 once foundational work is done.
- **Phase 5 (US3)**: Depends on Phase 2 completion and reuses validation primitives from US2 controller paths.
- **Phase 6 (Polish)**: Depends on completion of selected user stories.

### User Story Dependencies

- **US1 (P1)**: Independent after foundational completion.
- **US2 (P2)**: Independent after foundational completion; no functional dependency on US1.
- **US3 (P3)**: Depends on hum settings apply/save flow delivered in US2.

### Dependency Graph

- Setup -> Foundational -> US1
- Setup -> Foundational -> US2 -> US3
- US1 + US2 + US3 -> Polish

---

## Parallel Opportunities

- **Setup**: T002 and T003 can run in parallel.
- **Foundational**: T007 can run in parallel with T004-T006; T008 follows once controller model exists.
- **US1**: T009 and T012 can run in parallel; T013 follows T010/T012.
- **US2**: T015 and T017 can run in parallel; T018/T019 follow T016.
- **US3**: T021 and T023 can run in parallel; T025 follows T022.
- **Polish**: T026 and T028 can run in parallel.

### Parallel Example: User Story 1

```bash
Task: "T009 [US1] Add integration tests in tests/integration/test_playground_hum_indicator_states.py"
Task: "T012 [US1] Add indicator widgets in tabletalk/playground/gui.py"
```

### Parallel Example: User Story 2

```bash
Task: "T015 [US2] Add integration tests in tests/integration/test_playground_hum_settings_controls.py"
Task: "T017 [US2] Add settings panel controls in tabletalk/playground/gui.py"
```

### Parallel Example: User Story 3

```bash
Task: "T021 [US3] Add validation integration tests in tests/integration/test_playground_hum_settings_validation.py"
Task: "T023 [US3] Add inline validation rendering in tabletalk/playground/gui.py"
```

---

## Implementation Strategy

### MVP First (User Story 1)

1. Complete Phase 1 and Phase 2.
2. Complete Phase 3 (US1).
3. Validate US1 independently using indicator-state integration tests and manual hum trigger checks.
4. Demo MVP with clear hum-trigger visibility.

### Incremental Delivery

1. Ship MVP: US1 (trigger visibility).
2. Add US2: full hum settings control surface and persistence.
3. Add US3: strict validation blocking with clear error feedback.
4. Run polish and regression suite.

### Parallel Team Strategy

1. One developer handles controller/state tasks (`tabletalk/playground/controller.py`).
2. One developer handles GUI tasks (`tabletalk/playground/gui.py`).
3. One developer handles tests/contracts (`tests/integration`, `tests/contract`).
4. Merge per phase checkpoints to preserve independent story testability.

---

## Notes

- All tasks use the required checklist format with task ID, optional `[P]`, and `[US#]` labels for story tasks.
- Story phases are organized by spec priority (P1 -> P2 -> P3).
- Each story has explicit independent test criteria and can be validated on its own.
- Suggested MVP scope is Phase 3 (US1) after setup/foundational phases.
