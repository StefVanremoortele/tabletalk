"""
loader.py - Configuration loading helpers.
"""

from __future__ import annotations

import json
import os


def get_config_path(config_file: str = "config.json") -> str:
    base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
    return os.path.join(base_dir, config_file)


def load_config(config_path: str) -> dict:
    if not os.path.exists(config_path):
        raise FileNotFoundError(f"Config file not found: {config_path}")
    with open(config_path, "r") as f:
        config = json.load(f)
    return _validate_and_normalize(config)


def _validate_and_normalize(config: dict) -> dict:
    required = ("platforms", "voice_commands", "settings")
    for key in required:
        if key not in config:
            raise ValueError(f"Missing required config key: {key}")

    platforms = config.get("platforms", {})
    if not isinstance(platforms, dict) or not platforms:
        raise ValueError("config.platforms must be a non-empty object")
    for platform_key, platform_cfg in platforms.items():
        if not isinstance(platform_cfg, dict):
            raise ValueError(f"platform {platform_key} must be an object")
        if "keybindings" not in platform_cfg or not isinstance(
            platform_cfg["keybindings"], dict
        ):
            raise ValueError(f"platform {platform_key} requires keybindings object")

    voice_commands = config.get("voice_commands", {})
    if not isinstance(voice_commands, dict) or not voice_commands:
        raise ValueError("config.voice_commands must be a non-empty object")

    seen_phrases: set[str] = set()
    normalized_voice_commands: dict[str, list[str]] = {}
    for action, phrases in voice_commands.items():
        if not isinstance(phrases, list) or not phrases:
            raise ValueError(f"voice_commands.{action} must be a non-empty list")
        normalized: list[str] = []
        for phrase in phrases:
            if not isinstance(phrase, str):
                raise ValueError(f"voice_commands.{action} contains non-string phrase")
            cleaned = phrase.strip().lower()
            if not cleaned:
                raise ValueError(f"voice_commands.{action} contains empty phrase")
            if cleaned in seen_phrases:
                raise ValueError(f"duplicate voice phrase detected: {cleaned}")
            seen_phrases.add(cleaned)
            normalized.append(cleaned)
        normalized_voice_commands[action] = normalized
    config["voice_commands"] = normalized_voice_commands

    hum_cfg = config.get("settings", {}).get("hum_detector", {})
    if isinstance(hum_cfg, dict):
        min_duration = float(hum_cfg.get("min_duration", 0.0))
        max_duration = float(hum_cfg.get("max_duration", 0.0))
        rms_threshold = float(hum_cfg.get("rms_threshold", 0.0))
        rms_max = float(hum_cfg.get("rms_max", 0.0))
        if min_duration > max_duration:
            raise ValueError("hum_detector.min_duration must be <= hum_detector.max_duration")
        if rms_threshold > rms_max:
            raise ValueError("hum_detector.rms_threshold must be <= hum_detector.rms_max")

    return config
