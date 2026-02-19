from __future__ import annotations

from tabletalk.ui.overlay import OverlayBubble
from tests.helpers.fake_overlay_runtime import FakeClock, FakeOverlayRenderer


def _make_overlay() -> tuple[OverlayBubble, FakeClock, FakeOverlayRenderer]:
    clock = FakeClock(current=10.0)
    renderer = FakeOverlayRenderer()
    overlay = OverlayBubble(
        hold_duration_seconds=0.5,
        fade_duration_seconds=0.2,
        clock=clock.now,
        renderer=renderer,
    )
    return overlay, clock, renderer


def test_overlay_events_contract_accepts_valid_payload_and_state_shape() -> None:
    overlay, clock, _ = _make_overlay()

    result = overlay.publish_event(
        event_type="word",
        display_text="fold",
        occurred_at=clock.now(),
        sequence=1,
    )

    assert result["accepted"] is True
    assert result["applied_state"] == "visible_hold"
    state = overlay.get_state()
    assert state["state"] == "visible_hold"
    assert state["anchor_position"] == "bottom_left"
    assert state["opacity"] == 1.0


def test_overlay_rejects_out_of_order_sequence_for_replacement_contract() -> None:
    overlay, clock, _ = _make_overlay()

    first = overlay.publish_event("word", "call", occurred_at=clock.now(), sequence=5)
    second = overlay.publish_event("word", "raise", occurred_at=clock.now(), sequence=4)

    assert first["accepted"] is True
    assert second["accepted"] is False
    assert second["reason"] == "out_of_order"
    assert overlay.get_state()["current_text"] == "call"


def test_overlay_state_transition_visible_hold_to_fading_to_hidden() -> None:
    overlay, clock, _ = _make_overlay()

    overlay.publish_event("hum", "hum", occurred_at=clock.now(), sequence=1)
    assert overlay.get_state()["state"] == "visible_hold"

    clock.advance(0.5)
    overlay.tick()
    assert overlay.get_state()["state"] == "fading"

    clock.advance(0.21)
    overlay.tick()
    state = overlay.get_state()
    assert state["state"] == "hidden"
    assert state["current_text"] is None
