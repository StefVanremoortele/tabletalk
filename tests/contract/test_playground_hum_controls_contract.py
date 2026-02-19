from __future__ import annotations

from pathlib import Path

from tabletalk.playground.controller import PlaygroundController
from tests.helpers.hum_config_fixtures import make_hum_settings


def _config_path() -> str:
    return str(Path(__file__).resolve().parents[2] / "config.json")


def test_hum_settings_contract_contains_all_required_fields() -> None:
    controller = PlaygroundController(_config_path())
    settings = controller.get_hum_settings()
    assert set(settings.keys()) == {
        "enabled",
        "action",
        "min_duration",
        "max_duration",
        "cooldown",
        "rms_threshold",
        "rms_max",
        "debug",
    }


def test_hum_trigger_state_contract_contains_expected_keys() -> None:
    controller = PlaygroundController(_config_path())
    payload = controller.get_hum_trigger_state()
    assert set(payload.keys()) == {
        "state",
        "would_fire_action",
        "action",
        "last_event_at",
        "reason",
        "session_id",
    }


def test_apply_hum_settings_invalid_returns_blocking_errors() -> None:
    controller = PlaygroundController(_config_path())
    result = controller.apply_hum_settings(make_hum_settings(min_duration=2.0, max_duration=1.0))
    assert result["is_valid"] is False
    assert result["source"] == "apply"
    assert result["errors"]
    assert result["errors"][0]["blocking"] is True


def test_save_hum_settings_invalid_returns_source_save() -> None:
    controller = PlaygroundController(_config_path())
    result = controller.save_hum_settings(make_hum_settings(rms_threshold=2000.0, rms_max=1000.0))
    assert result["is_valid"] is False
    assert result["source"] == "save"
    assert any(err["field"] == "rms_threshold" for err in result["errors"])
