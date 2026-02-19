from __future__ import annotations

from pathlib import Path

from tabletalk.playground.controller import PlaygroundController


def _config_path() -> str:
    return str(Path(__file__).resolve().parents[2] / "config.json")


def test_hum_state_payload_shape_and_trigger_transition() -> None:
    controller = PlaygroundController(_config_path())
    controller.update_hum_settings({"enabled": True, "action": "next"})

    controller.update_monitoring_status("listening")
    controller._on_audio_level({"rms": 200.0, "peak": 300.0, "noise_gate_open": True})

    pre = controller.get_hum_trigger_state()
    assert pre["state"] in {"listening_no_trigger", "degraded"}

    controller._on_hum({"detected": True, "action": "next"})
    post = controller.get_hum_trigger_state()

    assert post["state"] == "triggered"
    assert post["would_fire_action"] is True
    assert post["action"] == "next"
