# Quickstart: Real-Time Speech Overlay Bubble

## Prerequisites

- Python dependencies installed from `C:\Users\clydez\source\repos\tabletalk\requirements.txt`.
- Valid Vosk model available at configured model path.
- Microphone input available on Windows desktop.

## Start the Application

1. From `C:\Users\clydez\source\repos\tabletalk`, run `python main.py`.
2. Confirm the application enters active listening mode.

## Verify Word Display

1. Speak a mapped command phrase clearly.
2. Confirm a top-center bubble appears with the latest recognized word.
3. Confirm the bubble remains visible for 0.5 seconds before beginning fade-out.

## Verify Hum Display

1. Ensure hum detection is enabled in config.
2. Produce a qualifying hum event.
3. Confirm the bubble displays `hum` at the same top-center position.

## Verify Replacement During Active Display

1. Trigger one event and immediately trigger another before fade completes.
2. Confirm the bubble text is replaced immediately with the newer event text.
3. Confirm the visibility timer restarts from the newer event.

## Verify Fade Lifecycle

1. Trigger a single event and do not provide new input.
2. Confirm the bubble transitions from fully visible to hidden through fade behavior.
3. Confirm no bubble remains visible during idle periods.

## Regression Focus

- Ensure only one bubble is ever visible at a time.
- Ensure recognition/hum processing remains responsive under rapid event bursts.
- Ensure pause/idle paths do not leave stale overlay text on screen.

## Verification Log

- 2026-02-19: Ran `pytest tests/contract/test_overlay_bubble_contract.py tests/integration/test_overlay_bubble_behavior.py -q` (10 passed).
- 2026-02-19: Ran `pytest tests/contract tests/integration -q` (43 passed).
