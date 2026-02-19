# Data Model: Playground Hum Trigger Visibility and Threshold Controls

## Entity: HumTriggerState

- Purpose: Represents the latest hum detection outcome displayed by the playground indicator.
- Fields:
- `state` (enum): `triggered`, `listening_no_trigger`, `suppressed_by_cooldown`, `inactive`, `degraded`
- `would_fire_action` (boolean)
- `action` (string)
- `last_event_at` (timestamp)
- `reason` (string, optional): Human-readable detail for inactive/suppressed/degraded states
- `session_id` (string)
- Validation rules:
- `action` must be present when `would_fire_action=true`.
- `state=triggered` implies `would_fire_action=true`.
- `state=suppressed_by_cooldown` implies `would_fire_action=false` and `reason` present.

## Entity: HumDetectorSettings

- Purpose: Editable and persisted hum detector configuration used by playground/main detection pipeline.
- Fields:
- `enabled` (boolean)
- `action` (string)
- `min_duration` (number)
- `max_duration` (number)
- `cooldown` (number)
- `rms_threshold` (number)
- `rms_max` (number)
- `debug` (boolean)
- Validation rules:
- `min_duration <= max_duration`
- `rms_threshold <= rms_max`
- Durations and thresholds are numeric and finite.

## Entity: HumSettingsValidationResult

- Purpose: Represents apply/save validation outcome for pending hum settings.
- Fields:
- `is_valid` (boolean)
- `errors` (array of ValidationError)
- `validated_at` (timestamp)
- `source` (enum): `apply`, `save`
- Validation rules:
- `errors` must be empty when `is_valid=true`.
- `errors` must contain at least one item when `is_valid=false`.

## Entity: ValidationError

- Purpose: Communicates a single actionable validation failure.
- Fields:
- `field` (string)
- `code` (string)
- `message` (string)
- `blocking` (boolean)

## Relationships

- One `HumDetectorSettings` snapshot produces one `HumSettingsValidationResult` per apply/save attempt.
- One `MonitoringSession` can emit many `HumTriggerState` updates over time.
- `HumTriggerState.action` is derived from active `HumDetectorSettings.action` when trigger conditions are met.

## State Transitions (HumTriggerState)

- `inactive -> listening_no_trigger` when hum detection is enabled and input becomes healthy.
- `listening_no_trigger -> triggered` when a qualifying hum event would fire action.
- `listening_no_trigger -> suppressed_by_cooldown` when a qualifying event is blocked by cooldown.
- `triggered -> listening_no_trigger` after UI refresh window and absence of new qualifying events.
- `any -> degraded` when session input health is degraded.
- `degraded -> listening_no_trigger` when input health recovers and detection is enabled.
- `any -> inactive` when hum detection is disabled.
