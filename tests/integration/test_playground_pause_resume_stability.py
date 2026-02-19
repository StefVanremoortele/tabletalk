from __future__ import annotations

from pathlib import Path

from tabletalk.playground.controller import PlaygroundController
from tabletalk.recognition.engine import VoiceCommand


def _config_path() -> str:
    return str(Path(__file__).resolve().parents[2] / "config.json")


def test_pause_resume_cycles_keep_feed_stable() -> None:
    controller = PlaygroundController(_config_path())
    controller.update_monitoring_status("listening")

    for idx in range(1, 6):
        controller.pause()
        controller._on_command(VoiceCommand(action="fold", raw_text=f"drop-{idx}"))
        controller.resume()
        controller._on_command(VoiceCommand(action="call", raw_text=f"keep-{idx}"))

    entries = controller.get_captured_words()["entries"]
    words = [entry["word"] for entry in entries]
    sequences = [entry["sequence"] for entry in entries]

    assert words == [f"[command] keep-{idx}" for idx in range(1, 6)]
    assert sequences == sorted(sequences)
    assert len(sequences) == len(set(sequences))
