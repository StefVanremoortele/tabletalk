# Research: Voice Keystroke Mapping + Shim Cleanup

## Decision 1: Keep package-based architecture and remove root shims after import audit

- Decision: Treat root-level compatibility modules as temporary migration artifacts and remove them once all imports use `tabletalk.*` package paths.
- Rationale: This reduces duplicate module surfaces, prevents stale import paths, and aligns runtime behavior with the refactored package layout.
- Alternatives considered:
  - Keep shims indefinitely (lower immediate risk, but preserves technical debt and ambiguous import targets).
  - Remove shims immediately without import audit (faster cleanup but high regression risk).

## Decision 2: Use `config.json` as persistent state with strict schema expectations

- Decision: Retain `C:\Users\clydez\source\repos\tabletalk\config.json` as the single persisted configuration source for mappings, recognition parameters, and hum settings.
- Rationale: Existing runtime and user workflow already depend on this file; avoiding migration keeps cleanup scoped and safe.
- Alternatives considered:
  - Migrate to YAML or TOML (better ergonomics but unnecessary migration work).
  - Split runtime and playground config files (adds maintenance overhead and drift risk).

## Decision 3: Keep local-only execution model (no network service requirement)

- Decision: Preserve in-process local execution for recognition and keystroke dispatch, and express functional contracts in OpenAPI only as design documentation for actions.
- Rationale: Feature requirements are desktop-local and latency sensitive; network indirection is not needed for current scope.
- Alternatives considered:
  - Introduce an HTTP service for control actions (adds complexity/security surface).
  - Omit formal contracts entirely (reduces design clarity and testability of expected behavior).

## Decision 4: Enforce safety-first trigger rules

- Decision: Require explicit listening state, selected target window, and recognized mapped action before dispatching any keystroke.
- Rationale: This directly supports FR-004/FR-005/FR-006 and the accidental-action prevention story.
- Alternatives considered:
  - Best-effort dispatch when window selection is stale (unsafe and error-prone).
  - Fallback dispatch to active foreground window (violates target-window constraint).

## Decision 5: Verification strategy for cleanup and core behavior

- Decision: Validate with `pytest`, linting (`ruff check .`), import-path search for legacy module usage, and runtime smoke tests (`python main.py`, `python main.py --playground`).
- Rationale: Combines automated and operator-level checks to catch both refactor regressions and runtime integration issues.
- Alternatives considered:
  - Unit tests only (can miss wiring/runtime issues).
  - Manual smoke tests only (insufficient regression protection).