from __future__ import annotations

import copy
import json
from pathlib import Path

from tabletalk.playground.controller import PlaygroundController
from tests.helpers.hum_config_fixtures import make_hum_settings


def _repo_config() -> Path:
    return Path(__file__).resolve().parents[2] / "config.json"


def _write_temp_config(tmp_path: Path) -> Path:
    source = _repo_config()
    payload = json.loads(source.read_text())
    destination = tmp_path / "config.json"
    destination.write_text(json.dumps(payload, indent=2))
    return destination


def test_all_hum_fields_supported_for_updates() -> None:
    controller = PlaygroundController(str(_repo_config()))
    expected = make_hum_settings(
        enabled=True,
        action="back",
        min_duration=0.2,
        max_duration=1.4,
        cooldown=0.7,
        rms_threshold=90.0,
        rms_max=900.0,
        debug=True,
    )

    result = controller.update_hum_settings(copy.deepcopy(expected))
    assert result["validation"]["is_valid"] is True

    settings = controller.get_hum_settings()
    for key, value in expected.items():
        assert settings[key] == value


def test_save_and_reload_hum_settings_persists_values(tmp_path: Path) -> None:
    config_path = _write_temp_config(tmp_path)
    controller = PlaygroundController(str(config_path))

    updated = make_hum_settings(
        enabled=True,
        action="next",
        min_duration=0.25,
        max_duration=0.9,
        cooldown=0.6,
        rms_threshold=120.0,
        rms_max=850.0,
        debug=False,
    )

    save_result = controller.save_hum_settings(updated)
    assert save_result["is_valid"] is True

    reloaded = PlaygroundController(str(config_path))
    settings = reloaded.get_hum_settings()
    for key, value in updated.items():
        assert settings[key] == value


def test_apply_accepts_numeric_string_inputs_and_normalizes_types() -> None:
    controller = PlaygroundController(str(_repo_config()))
    result = controller.apply_hum_settings(
        {
            "enabled": True,
            "action": "next",
            "min_duration": "0.25",
            "max_duration": "0.90",
            "cooldown": "0.60",
            "rms_threshold": "120",
            "rms_max": "850",
            "debug": False,
        }
    )
    assert result["is_valid"] is True
    settings = controller.get_hum_settings()
    assert isinstance(settings["min_duration"], float)
    assert isinstance(settings["max_duration"], float)
    assert isinstance(settings["cooldown"], float)
    assert isinstance(settings["rms_threshold"], float)
    assert isinstance(settings["rms_max"], float)
