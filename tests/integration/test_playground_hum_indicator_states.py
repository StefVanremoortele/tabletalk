from __future__ import annotations

import time
from pathlib import Path

from tabletalk.playground.controller import PlaygroundController


def _config_path() -> str:
    return str(Path(__file__).resolve().parents[2] / "config.json")


def test_indicator_states_triggered_inactive_degraded_and_cooldown() -> None:
    controller = PlaygroundController(_config_path())

    controller.update_hum_settings({"enabled": False})
    inactive = controller.get_hum_trigger_state()
    assert inactive["state"] == "inactive"

    controller.update_hum_settings({"enabled": True, "action": "next"})
    controller.update_monitoring_status("listening")
    controller._on_audio_level({"rms": 180.0, "peak": 260.0, "noise_gate_open": True})
    listening = controller.get_hum_trigger_state()
    assert listening["state"] == "listening_no_trigger"

    controller._on_hum({"detected": True, "action": "next"})
    triggered = controller.get_hum_trigger_state()
    assert triggered["state"] == "triggered"
    assert triggered["action"] == "next"

    controller._on_hum({"detected": False, "action": "next", "reason": "cooldown active"})
    suppressed = controller.get_hum_trigger_state()
    assert suppressed["state"] == "suppressed_by_cooldown"
    assert "cooldown" in (suppressed["reason"] or "")

    time.sleep(1.05)
    controller.update_monitoring_status("degraded")
    degraded = controller.get_hum_trigger_state()
    assert degraded["state"] == "degraded"


def test_indicator_tracks_last_action_label() -> None:
    controller = PlaygroundController(_config_path())
    controller.update_hum_settings({"enabled": True, "action": "back"})
    controller.update_monitoring_status("listening")
    controller._on_hum({"detected": True, "action": "back"})
    payload = controller.get_hum_trigger_state()
    assert payload["action"] == "back"
    assert payload["would_fire_action"] is True


def test_fresh_hum_trigger_is_not_immediately_overridden_to_degraded() -> None:
    controller = PlaygroundController(_config_path())
    controller.update_hum_settings({"enabled": True, "action": "next"})
    controller.update_monitoring_status("listening")
    controller._on_audio_level({"rms": 220.0, "peak": 330.0, "noise_gate_open": True})

    controller._on_hum({"detected": True, "action": "next"})
    controller.update_monitoring_status("degraded")
    payload = controller.get_hum_trigger_state()

    assert payload["state"] == "triggered"
    assert payload["would_fire_action"] is True
