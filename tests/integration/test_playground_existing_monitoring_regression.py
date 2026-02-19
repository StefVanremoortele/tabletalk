from __future__ import annotations

from pathlib import Path

from tabletalk.playground.controller import PlaygroundController
from tabletalk.recognition.engine import VoiceCommand


def _config_path() -> str:
    return str(Path(__file__).resolve().parents[2] / "config.json")


def test_existing_meters_and_feed_behavior_remain_available() -> None:
    controller = PlaygroundController(_config_path())
    controller.update_monitoring_status("listening")

    controller._on_audio_level({"rms": 220.0, "peak": 330.0, "noise_gate_open": True})
    hum = controller.get_hum_level()
    mic = controller.get_microphone_level()

    assert hum["value"] >= 0.0
    assert mic["value"] > 0.0

    controller._on_command(VoiceCommand(action="call", raw_text="call"))
    entries = controller.get_captured_words()["entries"]
    assert [entry["word"] for entry in entries] == ["[command] call"]
