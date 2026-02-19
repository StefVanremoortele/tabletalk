# Data Model: Voice Keystroke Mapping

## Entities

### ActionMapping

- Represents: A mapping from user input trigger to a poker action/keystroke.
- Fields:
  - `id` (string, stable key)
  - `trigger_type` (enum: `voice`, `hum`)
  - `trigger_value` (string; phrase for voice, profile key for hum)
  - `action` (string, e.g., `fold`, `call`, `raise`, `next`)
  - `keystroke` (string, platform-specific key sequence)
  - `enabled` (boolean)
- Relationships:
  - Belongs to `UserConfig`
  - Applied against the active `TargetWindow`

### TargetWindow

- Represents: A detected poker table window candidate and current routing target.
- Fields:
  - `window_id` (string/integer handle)
  - `title` (string)
  - `platform_key` (string)
  - `is_selected` (boolean)
  - `is_available` (boolean)
- Relationships:
  - Selected by `ListeningSession`
  - Used by `DispatchEvent`

### ListeningSession

- Represents: Runtime listening and routing control state.
- Fields:
  - `session_id` (string)
  - `status` (enum: `paused`, `listening`)
  - `started_at` (datetime)
  - `paused_at` (datetime|null)
  - `selected_window_id` (string/integer|null)
- Relationships:
  - References one selected `TargetWindow`
  - Produces `RecognitionEvent`

### RecognitionEvent

- Represents: A finalized recognition result from voice or hum processing.
- Fields:
  - `event_id` (string)
  - `source` (enum: `voice`, `hum`)
  - `raw_input` (string)
  - `confidence` (float 0.0-1.0)
  - `matched_action` (string|null)
  - `timestamp` (datetime)
- Relationships:
  - Evaluated against `ActionMapping`
  - May produce one `DispatchEvent`

### DispatchEvent

- Represents: A keystroke dispatch attempt to the selected target window.
- Fields:
  - `dispatch_id` (string)
  - `event_id` (string)
  - `window_id` (string/integer)
  - `keystroke` (string)
  - `status` (enum: `sent`, `ignored`, `failed`)
  - `reason` (string|null)
  - `latency_ms` (integer)
- Relationships:
  - Derived from `RecognitionEvent`
  - Targets `TargetWindow`

### LegacyShimInventory

- Represents: Root-level compatibility files planned for deletion after migration verification.
- Fields:
  - `module_name` (string)
  - `replacement_import` (string)
  - `delete_ready` (boolean)
- Relationships:
  - Verified by import audit and smoke tests

## Validation Rules

- Voice mapping phrases must be non-empty and normalized for case-insensitive matching.
- A hum mapping must reference exactly one configured action.
- `ListeningSession.status=paused` must prevent `DispatchEvent.status=sent`.
- `DispatchEvent.status=sent` requires an available and selected `TargetWindow`.
- `RecognitionEvent.matched_action=null` must produce `ignored` dispatch behavior.
- `DispatchEvent.latency_ms` must satisfy <=1000ms for acceptance compliance.
- A shim file can be marked `delete_ready=true` only after no legacy imports are found.

## State Transitions

- `ListeningSession`: `paused -> listening` on resume command.
- `ListeningSession`: `listening -> paused` on pause command.
- `RecognitionEvent`: `received -> matched|unmatched` after mapping evaluation.
- `DispatchEvent`: `pending -> sent|ignored|failed` after routing checks and key send attempt.
- `LegacyShimInventory`: `present -> delete_ready -> removed` after migration verification and file deletion.