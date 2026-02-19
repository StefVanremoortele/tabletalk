from __future__ import annotations

from pathlib import Path

from tabletalk.playground.controller import PlaygroundController
from tabletalk.recognition.engine import VoiceCommand


def _config_path() -> str:
    return str(Path(__file__).resolve().parents[2] / "config.json")


def test_feed_renders_command_entries_without_refresh_duplicates() -> None:
    controller = PlaygroundController(_config_path())
    controller.update_monitoring_status("listening")

    controller._on_command(VoiceCommand(action="call", raw_text="call"))

    first = controller.get_captured_words()["entries"]
    second = controller.get_captured_words()["entries"]

    assert [entry["word"] for entry in first] == ["[command] call"]
    assert len(first) == 1
    assert len(second) == 1
