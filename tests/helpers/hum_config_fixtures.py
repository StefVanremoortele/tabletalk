from __future__ import annotations

from copy import deepcopy

HUM_SETTINGS_BASE = {
    "enabled": True,
    "action": "next",
    "min_duration": 0.1,
    "max_duration": 1.0,
    "cooldown": 0.5,
    "rms_threshold": 100.0,
    "rms_max": 1000.0,
    "debug": False,
}


def make_hum_settings(**overrides: object) -> dict:
    payload = deepcopy(HUM_SETTINGS_BASE)
    payload.update(overrides)
    return payload
