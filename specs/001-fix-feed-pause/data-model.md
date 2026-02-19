# Data Model: Playground Feed and Pause Reliability

## Entities

### PlaygroundSessionState

- Represents: Current runtime diagnostic control state for the active playground session.
- Fields:
  - `session_id` (string)
  - `status` (enum: `listening`, `paused`)
  - `started_at` (datetime)
  - `last_status_change_at` (datetime)
- Relationships:
  - Governs whether `RecognitionEvent` can create `CapturedFeedEntry` records.

### RecognitionEvent

- Represents: A finalized recognition output emitted by the recognizer.
- Fields:
  - `event_id` (string)
  - `session_id` (string)
  - `text` (string)
  - `captured_at` (datetime)
  - `sequence` (integer, strictly increasing per session)
- Relationships:
  - May produce one or more `CapturedFeedEntry` records when session is listening.

### CapturedFeedEntry

- Represents: A single displayed feed entry derived from a recognition event token.
- Fields:
  - `entry_id` (string)
  - `session_id` (string)
  - `event_id` (string)
  - `word` (string)
  - `sequence` (integer, strictly increasing)
  - `rendered_at` (datetime)
- Relationships:
  - Belongs to exactly one `RecognitionEvent`.

## Validation Rules

- `RecognitionEvent.sequence` must strictly increase for each session.
- A `RecognitionEvent.event_id` can only be consumed once for feed insertion.
- `CapturedFeedEntry` must not be added when `PlaygroundSessionState.status=paused`.
- Feed refreshes without new recognition events must not change entry count.
- Feed display order must remain chronological by `CapturedFeedEntry.sequence`.

## State Transitions

- `PlaygroundSessionState`: `listening -> paused` on pause action.
- `PlaygroundSessionState`: `paused -> listening` on resume action.
- Feed pipeline: `new recognition event -> append once -> visible history`.
- While paused: `new recognition event -> suppressed for feed insertion`.
