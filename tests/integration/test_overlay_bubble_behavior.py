from __future__ import annotations

from tabletalk.ui.overlay import OverlayBubble
from tests.helpers.fake_overlay_runtime import FakeClock, FakeOverlayRenderer


def _make_overlay() -> tuple[OverlayBubble, FakeClock, FakeOverlayRenderer]:
    clock = FakeClock(current=100.0)
    renderer = FakeOverlayRenderer()
    overlay = OverlayBubble(
        hold_duration_seconds=0.5,
        fade_duration_seconds=0.25,
        clock=clock.now,
        renderer=renderer,
    )
    return overlay, clock, renderer


def test_word_event_renders_overlay_text() -> None:
    overlay, clock, _ = _make_overlay()

    overlay.publish_event("word", "fold", occurred_at=clock.now(), sequence=1)

    state = overlay.get_state()
    assert state["state"] == "visible_hold"
    assert state["current_text"] == "fold"


def test_hum_event_renders_hum_text() -> None:
    overlay, clock, _ = _make_overlay()

    overlay.publish_event("hum", "hum", occurred_at=clock.now(), sequence=1)

    state = overlay.get_state()
    assert state["current_text"] == "hum"


def test_replacement_during_visible_hold_uses_latest_text() -> None:
    overlay, clock, _ = _make_overlay()

    overlay.publish_event("word", "call", occurred_at=clock.now(), sequence=1)
    clock.advance(0.2)
    overlay.publish_event("word", "raise", occurred_at=clock.now(), sequence=2)

    state = overlay.get_state()
    assert state["state"] == "visible_hold"
    assert state["current_text"] == "raise"
    assert state["hold_until"] == clock.now() + 0.5


def test_replacement_during_fade_restores_full_opacity() -> None:
    overlay, clock, _ = _make_overlay()

    overlay.publish_event("word", "call", occurred_at=clock.now(), sequence=1)
    clock.advance(0.55)
    overlay.tick()
    assert overlay.get_state()["state"] == "fading"

    overlay.publish_event("hum", "hum", occurred_at=clock.now(), sequence=2)
    state = overlay.get_state()
    assert state["state"] == "visible_hold"
    assert state["current_text"] == "hum"
    assert state["opacity"] == 1.0


def test_hold_timing_is_half_second_before_fade() -> None:
    overlay, clock, _ = _make_overlay()

    overlay.publish_event("word", "fold", occurred_at=clock.now(), sequence=1)

    clock.advance(0.49)
    overlay.tick()
    assert overlay.get_state()["state"] == "visible_hold"

    clock.advance(0.02)
    overlay.tick()
    assert overlay.get_state()["state"] == "fading"


def test_overlay_hides_after_fade_and_idle() -> None:
    overlay, clock, _ = _make_overlay()

    overlay.publish_event("word", "fold", occurred_at=clock.now(), sequence=1)
    clock.advance(0.8)
    overlay.tick()

    state = overlay.get_state()
    assert state["state"] == "hidden"
    assert state["current_text"] is None


def test_reset_clears_stale_text() -> None:
    overlay, clock, _ = _make_overlay()

    overlay.publish_event("word", "fold", occurred_at=clock.now(), sequence=1)
    state = overlay.reset()

    assert state["state"] == "hidden"
    assert state["current_text"] is None
