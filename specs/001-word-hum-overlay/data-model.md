# Data Model: Real-Time Speech Overlay Bubble

## Entity: OverlayEvent

- Purpose: Represents a single display-triggering detection event from recognition or hum detection.
- Fields:
- `event_id` (string): Unique event identifier.
- `event_type` (enum): `word` or `hum`.
- `display_text` (string): Rendered text value (recognized word or literal `hum`).
- `occurred_at` (timestamp): Source event time.
- `received_at` (timestamp): Time overlay runtime accepted the event.
- `sequence` (integer): Monotonic ordering value for tie-break and diagnostics.
- Validation rules:
- `display_text` must be non-empty.
- `event_type=hum` implies `display_text=hum`.
- `sequence` must be greater than the previous accepted sequence in the active session.

## Entity: OverlayDisplayState

- Purpose: Current visual state of the single bubble shown to the user.
- Fields:
- `state` (enum): `hidden`, `visible_hold`, `fading`.
- `current_text` (string, optional): Currently rendered text.
- `current_event_id` (string, optional): Event currently driving the display.
- `display_started_at` (timestamp, optional): When current text became visible.
- `fade_started_at` (timestamp, optional): When fade phase began.
- `opacity` (number): Current visual opacity value between 0 and 1.
- `anchor_position` (enum): `top_center`.
- Validation rules:
- `state=hidden` implies `current_text` absent and `opacity=0`.
- `state=visible_hold` implies `opacity=1` and `fade_started_at` absent.
- `state=fading` implies `current_text` present and `fade_started_at` present.

## Entity: OverlayTimingWindow

- Purpose: Defines active timing behavior for each accepted event.
- Fields:
- `event_id` (string): Linked event.
- `hold_duration_seconds` (number): Fixed at `0.5`.
- `fade_duration_seconds` (number): Configured fade transition duration.
- `hold_until` (timestamp): Time when fade should begin.
- `fade_until` (timestamp): Time when state should become hidden.
- Validation rules:
- `hold_duration_seconds` must equal `0.5`.
- `fade_duration_seconds` must be greater than `0`.
- `hold_until` must be later than `display_started_at`.
- `fade_until` must be later than `hold_until`.

## Relationships

- One `OverlayEvent` creates one `OverlayTimingWindow`.
- One `OverlayDisplayState` references at most one active `OverlayEvent` at a time.
- A new `OverlayEvent` supersedes the current `OverlayTimingWindow` and replaces state text immediately.

## State Transitions (OverlayDisplayState)

- `hidden -> visible_hold` when a valid `OverlayEvent` is accepted.
- `visible_hold -> fading` when `hold_until` is reached and no newer event supersedes it.
- `fading -> hidden` when `fade_until` is reached and no newer event supersedes it.
- `visible_hold -> visible_hold` when a newer event arrives during hold (replace text, reset timing).
- `fading -> visible_hold` when a newer event arrives during fade (restore full visibility, replace text, reset timing).
