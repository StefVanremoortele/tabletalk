"""
playground_config.py - Helpers for reading and updating playground configuration.
"""

from __future__ import annotations

import json
from typing import Any

GUI_REFRESH_MS = 250
GUI_FEED_LIMIT = 200
METER_SMOOTHING_ALPHA = 0.28
INPUT_TIMEOUT_SEC = 2.0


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
