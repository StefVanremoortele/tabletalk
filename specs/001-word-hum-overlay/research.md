# Research: Real-Time Speech Overlay Bubble

## Decision 1: UI Runtime Model for Overlay Updates

- Decision: Use a single long-lived overlay presenter with event-driven update calls from recognition/hum callbacks, rather than creating a new window per event.
- Rationale: A single presenter guarantees FR-004 (only one bubble), simplifies text replacement (FR-007), and avoids repeated window creation overhead.
- Alternatives considered:
- Create/destroy one window per event. Rejected because overlap races can cause double-visibility and inconsistent fade timing.
- Queue multiple pending bubbles. Rejected because the spec requires showing only the latest event.

## Decision 2: Event Priority and Replacement Semantics

- Decision: The latest received event always wins immediately, regardless of whether the current bubble is in hold or fade state.
- Rationale: This directly satisfies FR-007 and FR-008 and keeps feedback aligned with the newest detection outcome.
- Alternatives considered:
- Let existing fade complete before replacement. Rejected because stale text remains visible.
- Debounce rapid events. Rejected because it can hide valid user input and violate most-recent feedback behavior.

## Decision 3: Timing Model for Visibility and Fade

- Decision: Use a two-stage lifecycle per event: hold visible for 0.5 seconds, then transition through fade to hidden; any new event resets both stages.
- Rationale: Matches FR-005/FR-006 while producing deterministic behavior for overlap edge cases.
- Alternatives considered:
- Fade immediately with no hold. Rejected because it shortens readability and conflicts with explicit 0.5-second visibility.
- Fixed instant hide at 0.5 seconds. Rejected because the feature explicitly asks to fade away.

## Decision 4: Placement and Screen Targeting

- Decision: Anchor the bubble to the top-center of the primary display with a stable vertical margin and adaptive width for text length.
- Rationale: This satisfies placement requirements while keeping the bubble readable and non-obstructive.
- Alternatives considered:
- Center of screen placement. Rejected because it obstructs active user workflows.
- Follow mouse or active window location. Rejected because behavior becomes unpredictable and harder to validate.

## Decision 5: Thread-Safe Integration Boundary

- Decision: Recognition/hum callbacks publish normalized overlay events to a lightweight handoff boundary; UI drawing happens only on the UI thread.
- Rationale: Protects audio loop throughput and prevents UI race conditions during rapid event bursts.
- Alternatives considered:
- Update UI directly from audio callback thread. Rejected due to thread-safety and responsiveness risks.
- Poll logs/feed to infer overlay text. Rejected because it adds delay and can miss short-lived updates.

## Decision 6: Testing Strategy

- Decision: Add contract tests for event payload/state shape and integration tests for timing/replace behavior under overlapping events.
- Rationale: The feature risk is behavioral regression (timing and replacement), which requires end-to-end verification.
- Alternatives considered:
- Manual verification only. Rejected because timing regressions are easy to reintroduce.
- Unit-only tests for helper methods. Rejected because thread handoff and lifecycle behavior require integration coverage.
