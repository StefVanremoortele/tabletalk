from __future__ import annotations

from dataclasses import dataclass

from tabletalk.routing.command_router import CommandRouter


@dataclass
class DummyCommand:
    action: str
    raw_text: str
    amount: int | None = None


def test_selected_window_only_routing(monkeypatch, mutable_config):
    sent = []

    monkeypatch.setattr(
        "tabletalk.routing.command_router.key_sender.send_keybinding_to_window",
        lambda hwnd, key: sent.append((hwnd, key)),
    )
    monkeypatch.setattr("tabletalk.routing.command_router.window_detector.is_window_available", lambda hwnd: True)

    router = CommandRouter(mutable_config)
    router.set_target_window(777, "ggpoker")

    result = router.handle_command(DummyCommand(action="fold", raw_text="fold"))

    assert result["status"] == "sent"
    assert sent == [(777, "f1")]