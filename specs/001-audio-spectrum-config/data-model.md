# Data Model: Playground Audio Spectrum Analyzer and Preprocessing Controls

## Entity: SpectrumSnapshot

- Purpose: Represents a single time-based visualization payload for current input frequency energy.
- Fields:
- `snapshot_id` (string)
- `session_id` (string)
- `captured_at` (timestamp)
- `signal_state` (enum): `active`, `low_signal`, `no_signal`, `degraded`
- `bands` (array of SpectrumBand)
- Validation rules:
- `bands` must be ordered from lowest to highest frequency.
- Frequency ranges in `bands` must not overlap.
- `signal_state=no_signal` implies near-zero energy across all bands.

## Entity: SpectrumBand

- Purpose: Represents one frequency segment in the rendered spectrum.
- Fields:
- `start_hz` (number)
- `end_hz` (number)
- `energy` (number)
- `normalized_level` (number, 0-100)
- Validation rules:
- `start_hz >= 0`
- `end_hz > start_hz`
- `normalized_level` must be between 0 and 100 inclusive.

## Entity: AudioPreprocessingSettings

- Purpose: Editable and persisted preprocessing settings applied to incoming audio.
- Fields:
- `filter_lowcut` (number)
- `filter_highcut` (number)
- `filter_order` (integer)
- `noise_gate_threshold_rms` (number)
- `normalize_target_peak` (number)
- Validation rules:
- All numeric fields must be finite.
- `filter_lowcut > 0`
- `filter_highcut > filter_lowcut`
- `filter_order >= 1`
- `noise_gate_threshold_rms >= 0`
- `normalize_target_peak > 0`

## Entity: AudioPreprocessingValidationResult

- Purpose: Represents apply/save validation outcome for pending preprocessing settings.
- Fields:
- `is_valid` (boolean)
- `errors` (array of ValidationError)
- `validated_at` (timestamp)
- `source` (enum): `apply`, `save`
- Validation rules:
- `errors` must be empty when `is_valid=true`.
- At least one `errors` item must exist when `is_valid=false`.

## Entity: ValidationError

- Purpose: Communicates one actionable preprocessing validation failure.
- Fields:
- `field` (string)
- `code` (string)
- `message` (string)
- `blocking` (boolean)

## Relationships

- One `MonitoringSession` can emit many `SpectrumSnapshot` records over time.
- One `AudioPreprocessingSettings` payload produces one `AudioPreprocessingValidationResult` per apply/save attempt.
- Accepted `AudioPreprocessingSettings` immediately influence subsequent `SpectrumSnapshot` behavior in active sessions.

## State Transitions

### Spectrum Signal State

- `no_signal -> active` when incoming audio energy rises above baseline.
- `active -> low_signal` when input remains present but below stable visualization threshold.
- `active|low_signal -> degraded` when monitoring input becomes unavailable.
- `degraded -> active|low_signal` when input health recovers.

### Settings Lifecycle

- `loaded -> edited` when user changes one or more preprocessing fields.
- `edited -> invalid` when validation detects type/range/order failures.
- `edited -> applied` when validation passes and runtime accepts updates.
- `applied -> persisted` when save operation succeeds.
