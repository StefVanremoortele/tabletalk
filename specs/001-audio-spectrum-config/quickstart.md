# Quickstart: Playground Audio Spectrum Analyzer and Preprocessing Controls

## Prerequisites

- Python dependencies installed from `requirements.txt`.
- A valid Vosk model available at configured model path.
- Microphone input available and selectable by the runtime.

## Start Playground

1. From repository root, run `python main.py --playground`.
2. Confirm monitor window opens and status reaches listening.
3. For automated regression checks, run `pytest tests/integration tests/contract`.

## Verify Spectrum Visualization

1. Speak or play a steady low-frequency source.
2. Confirm lower-frequency spectrum regions show stronger activity than higher regions.
3. Switch to a higher-frequency source and confirm energy shifts upward.
4. Stop input and confirm the visualization indicates low/no signal rather than appearing frozen.

## Verify Audio Preprocessing Controls Coverage

1. Open preprocessing controls in playground.
2. Confirm all `settings.audio_preprocessing` fields are visible and editable:
- `filter_lowcut`
- `filter_highcut`
- `filter_order`
- `noise_gate_threshold_rms`
- `normalize_target_peak`

## Verify Apply and Save

1. Change one or more preprocessing fields and choose apply.
2. Confirm updates take effect in the active session.
3. Choose save, restart playground, and verify the same values are loaded from config.

## Verify Validation Blocking

1. Set `filter_highcut` less than or equal to `filter_lowcut` and attempt apply/save.
2. Confirm operation is blocked with a clear field-level message.
3. Set `filter_order` to a non-positive or non-numeric value and attempt apply/save.
4. Confirm operation is blocked with a clear field-level message.
5. Correct values and verify apply/save succeeds.

## Regression Checks

1. Confirm existing hum and microphone meters still update.
2. Confirm captured-word feed still updates as before.
3. Confirm pause/resume behavior remains unchanged while spectrum and controls are present.

## Verification Log

- 2026-02-19: Ran `pytest tests/contract tests/integration -q` with `33 passed`.
- 2026-02-19: `ruff check tabletalk tests` could not run because `ruff` is not installed in this environment.
