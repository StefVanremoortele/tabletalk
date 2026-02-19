# Data Model: Playground Audio Monitoring GUI

## Entities

### MonitoringSession

- Represents: A single active playground run supplying live diagnostics to the GUI.
- Fields:
  - `session_id` (string)
  - `status` (enum: `starting`, `running`, `degraded`, `stopped`)
  - `started_at` (datetime)
  - `last_update_at` (datetime)
  - `input_available` (boolean)
- Relationships:
  - Owns many `HumLevelReading`
  - Owns many `MicrophoneLevelReading`
  - Owns many `CapturedWordEntry`

### HumLevelReading

- Represents: One sampled hum-noise value displayed by the gauge.
- Fields:
  - `reading_id` (string)
  - `session_id` (string)
  - `value` (number; normalized diagnostic scale)
  - `captured_at` (datetime)
- Relationships:
  - Belongs to one `MonitoringSession`

### MicrophoneLevelReading

- Represents: One sampled microphone loudness value displayed by the level meter.
- Fields:
  - `reading_id` (string)
  - `session_id` (string)
  - `value` (number; normalized diagnostic scale)
  - `captured_at` (datetime)
- Relationships:
  - Belongs to one `MonitoringSession`

### CapturedWordEntry

- Represents: A recognized word token shown in the chronological feed.
- Fields:
  - `entry_id` (string)
  - `session_id` (string)
  - `word` (string)
  - `source_timestamp` (datetime)
  - `received_at` (datetime)
  - `sequence` (integer)
- Relationships:
  - Belongs to one `MonitoringSession`

## Validation Rules

- `MonitoringSession.status=running` requires periodic updates no less frequent than once per second.
- `HumLevelReading.value` and `MicrophoneLevelReading.value` must be valid finite numeric values.
- If audio input is unavailable, session status transitions to `degraded` and latest meters must not crash rendering.
- `CapturedWordEntry.word` must be non-empty after trimming; empty/partial tokens are ignored.
- `CapturedWordEntry.sequence` must be strictly increasing within a session.
- Feed retention is bounded to the latest 200 `CapturedWordEntry` records.

## State Transitions

- `MonitoringSession`: `starting -> running` when first valid audio metrics arrive.
- `MonitoringSession`: `running -> degraded` when audio or recognition input is unavailable.
- `MonitoringSession`: `degraded -> running` when live input resumes.
- `MonitoringSession`: `running|degraded -> stopped` when playground session ends.
- Word feed: `append -> trim` when entry count exceeds 200.
