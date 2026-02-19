# Research: Playground Audio Monitoring GUI

## Decision 1: Use an in-process desktop GUI for playground diagnostics

- Decision: Represent hum, mic level, and recognized words in the same local process as the playground runtime.
- Rationale: The feature is diagnostic and local-first, so in-process rendering minimizes latency and avoids service orchestration complexity.
- Alternatives considered:
  - External web dashboard process (adds startup and synchronization complexity).
  - Console-only output (does not satisfy the requested visual gauges/meters).

## Decision 2: Select Tkinter as the GUI toolkit

- Decision: Use Python's standard Tkinter toolkit for gauge/meter/feed display.
- Rationale: It is available with Python by default, avoids extra package dependencies, and is sufficient for low-frequency diagnostic visual updates.
- Alternatives considered:
  - PyQt/PySide (richer UI but adds heavyweight dependency and packaging complexity).
  - DearPyGui (fast rendering but adds non-standard dependency surface).

## Decision 3: Standardize update cadence and smoothing behavior

- Decision: Refresh UI state on a fixed 1 Hz minimum cadence with lightweight smoothing for meter stability.
- Rationale: Matches spec requirements for responsiveness and preserves readability over long sessions.
- Alternatives considered:
  - Event-only updates with no cadence floor (can appear frozen during sparse events).
  - High-frequency redraw loops (higher CPU use with little user value for diagnostics).

## Decision 4: Bound captured word feed size to the latest 200 entries

- Decision: Keep only the most recent 200 captured words in-session.
- Rationale: Satisfies FR-007 and prevents unbounded memory/UI growth in long-running sessions.
- Alternatives considered:
  - Unlimited feed history (memory growth risk).
  - Persist feed to file/database (out of scope for transient diagnostics).

## Decision 5: Define design contracts as local interaction interfaces

- Decision: Produce an OpenAPI design contract that documents local monitoring/session read models and control actions.
- Rationale: Maintains consistency with repository planning artifacts and supports future contract and integration tests even without a networked deployment.
- Alternatives considered:
  - No contract artifact (less clarity for expected payloads and acceptance tests).
  - GraphQL contract (unnecessary complexity for simple state surfaces).
