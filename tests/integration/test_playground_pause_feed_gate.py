from __future__ import annotations

from pathlib import Path

from tabletalk.playground.controller import PlaygroundController
from tabletalk.recognition.engine import VoiceCommand


def _config_path() -> str:
    return str(Path(__file__).resolve().parents[2] / "config.json")


def test_pause_blocks_feed_writes_until_resume() -> None:
    controller = PlaygroundController(_config_path())
    controller.update_monitoring_status("listening")

    controller.pause()
    controller._on_command(VoiceCommand(action="fold", raw_text="fold"))
    assert controller.get_captured_words()["entries"] == []

    controller.resume()
    controller._on_command(VoiceCommand(action="call", raw_text="call"))

    entries = controller.get_captured_words()["entries"]
    assert [entry["word"] for entry in entries] == ["[command] call"]
