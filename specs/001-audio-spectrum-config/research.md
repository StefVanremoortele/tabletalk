# Research: Playground Audio Spectrum Analyzer and Preprocessing Controls

## Decision 1: Spectrum Source and Fidelity

- Decision: Use the live microphone stream used by playground monitoring as the source for the spectrum view, with each display update representing the latest available signal snapshot.
- Rationale: This provides direct visibility into current low/high content and avoids divergence from what users are actually feeding into the recognizer pipeline.
- Alternatives considered:
- Show spectrum from post-recognition text confidence only. Rejected because it does not represent frequency content.
- Show spectrum from a separately captured audio device stream. Rejected due to inconsistency risk with active monitoring input.

## Decision 2: Spectrum Readability Model

- Decision: Present a continuous low-to-high frequency visualization and include explicit low-signal/no-signal state handling.
- Rationale: The feature goal is to inspect lows/highs quickly; explicit low-signal behavior prevents users from misreading an empty graph as a rendering failure.
- Alternatives considered:
- Show only a single aggregate loudness meter. Rejected because it cannot distinguish lows from highs.
- Show only coarse low/high buckets with no full spectrum. Rejected because it limits troubleshooting for mid-band behavior.

## Decision 3: Audio Preprocessing Control Surface

- Decision: Expose all fields under `settings.audio_preprocessing`: `filter_lowcut`, `filter_highcut`, `filter_order`, `noise_gate_threshold_rms`, and `normalize_target_peak`.
- Rationale: The feature explicitly requests configurability of audio preprocessing properties from config.
- Alternatives considered:
- Expose only thresholds (`noise_gate_threshold_rms`, `normalize_target_peak`). Rejected because it omits filter behavior controls.
- Expose only filter settings. Rejected because gating/normalization directly affect usability and recognition quality.

## Decision 4: Validation Rules Before Apply/Save

- Decision: Block apply/save when preprocessing values violate type or range constraints, including filter ordering and positive numeric expectations.
- Rationale: Invalid preprocessing values can cause unreliable behavior or runtime filter errors; blocking early keeps sessions predictable.
- Alternatives considered:
- Allow invalid values and rely on downstream failure. Rejected due to poor user feedback and unstable runtime behavior.
- Auto-correct invalid values silently. Rejected because hidden mutation makes tuning non-deterministic.

## Decision 5: Runtime Apply and Persistence Behavior

- Decision: Keep two explicit actions: apply updates for the active session and save updates for persistence to config.
- Rationale: This matches existing playground control patterns and supports fast iteration plus repeatability across restarts.
- Alternatives considered:
- Save-only updates. Rejected because it slows tuning loops.
- Auto-save every edit. Rejected because accidental edits would persist unexpectedly.

## Decision 6: Contracting and Test Strategy

- Decision: Define a local API-style contract for session, spectrum, preprocessing get/update, apply, and save operations; validate with contract and integration tests.
- Rationale: A formal contract gives stable payload expectations despite internal GUI wiring and reduces regression risk for state/validation flows.
- Alternatives considered:
- No contract artifact for local-only feature. Rejected because plan workflow requires explicit contracts and testable interfaces.
- Unit tests only for parsing/validation helpers. Rejected because behavior spans controller state, GUI update timing, and persistence integration.
