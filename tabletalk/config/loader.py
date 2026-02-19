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
        return json.load(f)
