# Quickstart: Playground Hum Trigger Visibility and Threshold Controls

## Prerequisites

- Python dependencies installed from `requirements.txt`.
- A valid Vosk model available at configured model path.
- Microphone input available.

## Start Playground

1. From repository root, run `python main.py --playground`.
2. Confirm monitor window opens and status progresses to listening.

## Verify Hum Trigger Indicator

1. Ensure hum detection is enabled in controls.
2. Produce a qualifying hum.
3. Confirm indicator enters triggered state and shows the mapped action.
4. Stop humming and confirm indicator returns to non-triggered listening state.

## Verify All Hum Controls Are Present

1. Open hum detector controls.
2. Confirm these fields are visible and editable:
- `enabled`
- `action`
- `min_duration`
- `max_duration`
- `cooldown`
- `rms_threshold`
- `rms_max`
- `debug`

## Verify Apply and Save

1. Change one or more values and select apply.
2. Verify new behavior takes effect in same session.
3. Select save, restart playground, and verify values persist.

## Verify Validation Blocking

1. Set `min_duration` greater than `max_duration` and attempt apply/save.
2. Confirm operation is blocked with clear correction message.
3. Set `rms_threshold` greater than `rms_max` and attempt apply/save.
4. Confirm operation is blocked with clear correction message.
5. Correct values and verify apply/save succeeds.

## Verify Edge States

1. Disable hum detection and confirm indicator shows inactive state.
2. Re-enable and trigger rapid hum events to observe cooldown suppression state.
3. Pause/resume session and confirm indicator and controls remain consistent.

## Verification Log

- 2026-02-19: Ran `pytest tests/contract tests/integration` with all tests passing (25 passed).
- 2026-02-19: Verified hum-trigger state contract, settings controls, validation blocking, and monitoring regression tests added for this feature.
