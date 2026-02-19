# Research: Playground Hum Trigger Visibility and Threshold Controls

## Decision 1: Trigger Indicator Semantics

- Decision: The playground indicator represents the latest hum-trigger outcome from the same detection callback path that would produce a hum-driven action in main mode.
- Rationale: This preserves behavioral parity with real command triggering and avoids false confidence from raw audio level heuristics.
- Alternatives considered:
- Use only RMS gauge threshold crossing as trigger signal. Rejected because this ignores duration/cooldown logic and can misreport trigger readiness.
- Add a separate detection algorithm for playground-only indication. Rejected because it would diverge from production behavior.

## Decision 2: Visible State Model for User Feedback

- Decision: Indicator state model includes `triggered`, `listening-no-trigger`, `suppressed-by-cooldown`, and `inactive/degraded`.
- Rationale: Edge cases in the spec require users to distinguish no detection from suppression or inactive conditions.
- Alternatives considered:
- Binary triggered/not-triggered indicator only. Rejected due to ambiguity in cooldown and disabled/degraded modes.
- Text-only logging in feed without persistent state. Rejected because the requirement asks for clearly visible indication.

## Decision 3: Scope of Configurable Controls

- Decision: Expose all current fields under `settings.hum_detector`: `enabled`, `action`, `min_duration`, `max_duration`, `cooldown`, `rms_threshold`, `rms_max`, `debug`.
- Rationale: The feature explicitly asks to use all parameters defined in config; this list is the complete current set.
- Alternatives considered:
- Expose only numeric threshold fields. Rejected because this omits behavior-affecting booleans/action fields.
- Expose a subset based on current UI size constraints. Rejected because it violates FR-004.

## Decision 4: Validation and Apply/Save Flow

- Decision: Apply/save is blocked for invalid threshold combinations with explicit inline error messaging, while retaining current in-session draft values for user correction.
- Rationale: This enforces safe configuration without forcing users to re-enter values after validation failure.
- Alternatives considered:
- Auto-correct invalid combinations silently. Rejected because hidden mutation harms tuning predictability.
- Allow invalid apply but warn only. Rejected because loader/main behavior can reject or mis-handle invalid constraints.

## Decision 5: Contract Surface for Planning

- Decision: Define a local monitor/control contract that includes session snapshot retrieval, hum settings retrieval/update, validation responses, and save/apply operations.
- Rationale: Even though this is a local desktop app, explicit contracts clarify expected payloads and testable behavior for Phase 2 tasks.
- Alternatives considered:
- No contract artifact because GUI is internal. Rejected because plan workflow requires explicit contracts from user actions.
- Represent only GUI widget specs. Rejected because data/behavior contracts are better for integration and regression testing.

## Decision 6: Test Strategy

- Decision: Add integration tests for indicator-state transitions and apply/save validation outcomes; add/extend contract tests for payload shape and field coverage.
- Rationale: This feature crosses controller state, UI update timing, and config persistence behavior.
- Alternatives considered:
- UI-manual verification only. Rejected due to regression risk.
- Unit tests only around helper functions. Rejected because state transitions depend on integration between engine callbacks and controller state.
