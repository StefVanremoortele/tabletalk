from __future__ import annotations

from dataclasses import dataclass

from tabletalk.routing.command_router import CommandRouter


@dataclass
class DummyCommand:
    action: str
    raw_text: str
    amount: int | None = None


def test_mapped_hum_action_dispatches_to_selected_window(monkeypatch, mutable_config):
    sent = []

    def _send(hwnd: int, key: str):
        sent.append((hwnd, key))

    monkeypatch.setattr("tabletalk.routing.command_router.key_sender.send_keybinding_to_window", _send)
    monkeypatch.setattr("tabletalk.routing.command_router.window_detector.is_window_available", lambda hwnd: True)

    router = CommandRouter(mutable_config)
    router.set_target_window(73, "ggpoker")

    result = router.handle_command(DummyCommand(action="fold", raw_text="[hum]"))

    assert result["status"] == "sent"
    assert sent == [(73, "f1")]
