# Research: Playground Feed and Pause Reliability

## Decision 1: Feed updates must be event-driven, not refresh-driven

- Decision: Append feed entries only when a new finalized recognition event arrives.
- Rationale: This directly prevents repeated rendering of prior input during UI refresh cycles.
- Alternatives considered:
  - Rebuild feed list each refresh from last recognized text (causes duplicate/stale entries).
  - Clear and reinsert full history each refresh (unnecessary churn and visual instability).

## Decision 2: De-duplicate by event identity and sequence progression

- Decision: Track recognition-event progression (event id or monotonic sequence) and accept each event once.
- Rationale: This guarantees idempotent UI refresh behavior and one-time rendering for captured input.
- Alternatives considered:
  - De-duplication by raw text only (fails when repeated valid words occur in separate events).
  - Time-window-only filtering (can drop valid fast utterances or still duplicate stale ones).

## Decision 3: Pause acts as a hard gate for recognition-driven feed writes

- Decision: While paused, ignore/suppress feed write operations sourced from recognition callbacks.
- Rationale: This makes pause behavior deterministic for operator diagnostics and safety.
- Alternatives considered:
  - Pause only command dispatch but keep feed writes active (does not satisfy user expectation).
  - Soft pause using delayed queue replay on resume (replays stale events and causes confusion).

## Decision 4: Resume only processes newly arriving recognition events

- Decision: On resume, continue with fresh events only and do not replay suppressed/stale buffered events.
- Rationale: Prevents stale feed bursts and maintains chronological trust in diagnostics.
- Alternatives considered:
  - Replay paused backlog on resume (reintroduces old context unexpectedly).
  - Reset all history on resume (destroys useful recent diagnostic context).

## Decision 5: Validate with contract-style state reads and manual pause cycles

- Decision: Verify behavior using test runs plus manual playground cycles (pause/resume + speech checks) and contract-aligned state inspection.
- Rationale: This combination confirms both internal correctness and user-visible behavior.
- Alternatives considered:
  - Unit checks only (insufficient for interactive pause/feed behavior).
  - Manual checks only (insufficient for regression safety).
