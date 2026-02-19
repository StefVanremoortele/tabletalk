"""
playground_config.py - Helpers for reading and updating playground configuration.
"""

from __future__ import annotations

import json
import math
import time
from dataclasses import asdict, dataclass
from typing import Any

GUI_REFRESH_MS = 250
GUI_FEED_LIMIT = 200
METER_SMOOTHING_ALPHA = 0.28
INPUT_TIMEOUT_SEC = 2.0
GUI_SPECTRUM_BANDS = 24
GUI_SPECTRUM_WIDTH = 520
GUI_SPECTRUM_HEIGHT = 120

HUM_DETECTOR_FIELDS = (
    "enabled",
    "action",
    "min_duration",
    "max_duration",
    "cooldown",
    "rms_threshold",
    "rms_max",
    "debug",
)

HUM_DETECTOR_DEFAULTS: dict[str, Any] = {
    "enabled": False,
    "action": "next",
    "min_duration": 0.1,
    "max_duration": 1.0,
    "cooldown": 0.5,
    "rms_threshold": 100.0,
    "rms_max": 1000.0,
    "debug": False,
}

AUDIO_PREPROCESSING_FIELDS = (
    "filter_lowcut",
    "filter_highcut",
    "filter_order",
    "noise_gate_threshold_rms",
    "normalize_target_peak",
)

AUDIO_PREPROCESSING_DEFAULTS: dict[str, Any] = {
    "filter_lowcut": 300.0,
    "filter_highcut": 3000.0,
    "filter_order": 4,
    "noise_gate_threshold_rms": 50.0,
    "normalize_target_peak": 20000.0,
}


@dataclass
class ValidationError:
    field: str
    code: str
    message: str
    blocking: bool = True


@dataclass
class HumSettingsValidationResult:
    is_valid: bool
    errors: list[ValidationError]
    validated_at: float
    source: str


@dataclass
class AudioPreprocessingValidationResult:
    is_valid: bool
    errors: list[ValidationError]
    validated_at: float
    source: str


def load_config(path: str) -> dict:
    with open(path, "r") as f:
        return json.load(f)


def save_config(path: str, config: dict) -> None:
    with open(path, "w") as f:
        json.dump(config, f, indent=2)


def parse_value(raw: str) -> Any:
    """Parse a CLI value as JSON if possible, otherwise return as string."""
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return raw


def update_config_value(config: dict, path: str, value: Any) -> None:
    """Update a nested config path like 'settings.hum_detector.rms_threshold'."""
    parts = path.split(".")
    cursor = config
    for part in parts[:-1]:
        if part not in cursor or not isinstance(cursor[part], dict):
            cursor[part] = {}
        cursor = cursor[part]
    cursor[parts[-1]] = value


def add_voice_phrase(config: dict, action: str, phrase: str) -> None:
    voice_commands = config.setdefault("voice_commands", {})
    phrases = voice_commands.setdefault(action, [])
    if phrase not in phrases:
        phrases.append(phrase)


def remove_voice_phrase(config: dict, action: str, phrase: str) -> bool:
    voice_commands = config.get("voice_commands", {})
    phrases = voice_commands.get(action, [])
    if phrase in phrases:
        phrases.remove(phrase)
        return True
    return False


def get_hum_detector_settings(config: dict) -> dict:
    settings = config.setdefault("settings", {})
    current = settings.get("hum_detector", {})
    if not isinstance(current, dict):
        current = {}

    merged: dict[str, Any] = {}
    for key in HUM_DETECTOR_FIELDS:
        merged[key] = current.get(key, HUM_DETECTOR_DEFAULTS[key])
    return merged


def get_audio_preprocessing_settings(config: dict) -> dict:
    settings = config.setdefault("settings", {})
    current = settings.get("audio_preprocessing", {})
    if not isinstance(current, dict):
        current = {}

    merged: dict[str, Any] = {}
    for key in AUDIO_PREPROCESSING_FIELDS:
        merged[key] = current.get(key, AUDIO_PREPROCESSING_DEFAULTS[key])
    return merged


def set_hum_detector_settings(config: dict, updates: dict[str, Any]) -> dict:
    settings = config.setdefault("settings", {})
    hum = settings.setdefault("hum_detector", {})
    for key in HUM_DETECTOR_FIELDS:
        if key in updates:
            hum[key] = updates[key]
    return get_hum_detector_settings(config)


def set_audio_preprocessing_settings(config: dict, updates: dict[str, Any]) -> dict:
    settings = config.setdefault("settings", {})
    audio = settings.setdefault("audio_preprocessing", {})
    for key in AUDIO_PREPROCESSING_FIELDS:
        if key in updates:
            audio[key] = updates[key]
    return get_audio_preprocessing_settings(config)


def validate_hum_detector_settings(
    values: dict[str, Any], source: str = "apply"
) -> HumSettingsValidationResult:
    errors: list[ValidationError] = []
    checked = dict(values)
    numeric_fields = ("min_duration", "max_duration", "cooldown", "rms_threshold", "rms_max")

    for field in numeric_fields:
        raw = checked.get(field, HUM_DETECTOR_DEFAULTS[field])
        try:
            cast = float(raw)
            if not math.isfinite(cast):
                raise ValueError("non-finite")
            checked[field] = cast
        except (TypeError, ValueError):
            errors.append(
                ValidationError(
                    field=field,
                    code="type_invalid",
                    message=f"{field} must be a finite number",
                )
            )

    if not errors:
        if checked["min_duration"] > checked["max_duration"]:
            errors.append(
                ValidationError(
                    field="min_duration",
                    code="range_order_invalid",
                    message="min_duration must be <= max_duration",
                )
            )
        if checked["rms_threshold"] > checked["rms_max"]:
            errors.append(
                ValidationError(
                    field="rms_threshold",
                    code="range_order_invalid",
                    message="rms_threshold must be <= rms_max",
                )
            )

    return HumSettingsValidationResult(
        is_valid=len(errors) == 0,
        errors=errors,
        validated_at=time.time(),
        source=source,
    )


def validate_audio_preprocessing_settings(
    values: dict[str, Any], source: str = "apply"
) -> AudioPreprocessingValidationResult:
    errors: list[ValidationError] = []
    checked = dict(values)

    for field in AUDIO_PREPROCESSING_FIELDS:
        raw = checked.get(field, AUDIO_PREPROCESSING_DEFAULTS[field])
        try:
            cast = float(raw)
            if not math.isfinite(cast):
                raise ValueError("non-finite")
            checked[field] = cast
        except (TypeError, ValueError):
            errors.append(
                ValidationError(
                    field=field,
                    code="type_invalid",
                    message=f"{field} must be a finite number",
                )
            )

    if not errors:
        if checked["filter_lowcut"] <= 0:
            errors.append(
                ValidationError(
                    field="filter_lowcut",
                    code="range_invalid",
                    message="filter_lowcut must be > 0",
                )
            )
        if checked["filter_highcut"] <= checked["filter_lowcut"]:
            errors.append(
                ValidationError(
                    field="filter_highcut",
                    code="order_invalid",
                    message="filter_highcut must be > filter_lowcut",
                )
            )
        if checked["filter_order"] < 1 or int(checked["filter_order"]) != checked["filter_order"]:
            errors.append(
                ValidationError(
                    field="filter_order",
                    code="range_invalid",
                    message="filter_order must be a positive integer",
                )
            )
        if checked["noise_gate_threshold_rms"] < 0:
            errors.append(
                ValidationError(
                    field="noise_gate_threshold_rms",
                    code="range_invalid",
                    message="noise_gate_threshold_rms must be >= 0",
                )
            )
        if checked["normalize_target_peak"] <= 0:
            errors.append(
                ValidationError(
                    field="normalize_target_peak",
                    code="range_invalid",
                    message="normalize_target_peak must be > 0",
                )
            )

    return AudioPreprocessingValidationResult(
        is_valid=len(errors) == 0,
        errors=errors,
        validated_at=time.time(),
        source=source,
    )


def validation_result_to_dict(result: Any) -> dict:
    payload = asdict(result)
    payload["errors"] = [asdict(item) for item in result.errors]
    return payload


def normalize_hum_detector_settings(values: dict[str, Any]) -> dict[str, Any]:
    normalized = dict(values)
    normalized["enabled"] = bool(normalized.get("enabled", HUM_DETECTOR_DEFAULTS["enabled"]))
    normalized["debug"] = bool(normalized.get("debug", HUM_DETECTOR_DEFAULTS["debug"]))
    normalized["action"] = str(normalized.get("action", HUM_DETECTOR_DEFAULTS["action"]))

    for field in ("min_duration", "max_duration", "cooldown", "rms_threshold", "rms_max"):
        raw = normalized.get(field, HUM_DETECTOR_DEFAULTS[field])
        normalized[field] = float(raw)
    return normalized


def normalize_audio_preprocessing_settings(values: dict[str, Any]) -> dict[str, Any]:
    normalized = dict(values)
    normalized["filter_lowcut"] = float(
        normalized.get("filter_lowcut", AUDIO_PREPROCESSING_DEFAULTS["filter_lowcut"])
    )
    normalized["filter_highcut"] = float(
        normalized.get("filter_highcut", AUDIO_PREPROCESSING_DEFAULTS["filter_highcut"])
    )
    normalized["filter_order"] = int(
        float(normalized.get("filter_order", AUDIO_PREPROCESSING_DEFAULTS["filter_order"]))
    )
    normalized["noise_gate_threshold_rms"] = float(
        normalized.get(
            "noise_gate_threshold_rms",
            AUDIO_PREPROCESSING_DEFAULTS["noise_gate_threshold_rms"],
        )
    )
    normalized["normalize_target_peak"] = float(
        normalized.get(
            "normalize_target_peak",
            AUDIO_PREPROCESSING_DEFAULTS["normalize_target_peak"],
        )
    )
    return normalized
