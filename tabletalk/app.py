"""
app.py - Application entrypoint wiring.
"""

from __future__ import annotations

from tabletalk.config.loader import load_config
from tabletalk.playground.controller import run_playground
from tabletalk.recognition.engine import VoiceEngine
from tabletalk.routing.command_router import CommandRouter
from tabletalk.ui.overlay import OverlayPresenter


def print_banner(config: dict) -> None:
    print("=" * 55)
    print("  TableNinja - Voice-Controlled Poker Assistant")
    print("=" * 55)
    print()
    print("Platforms configured:")
    for key, plat in config["platforms"].items():
        print(f"  - {key} (window contains: '{plat['window_title_contains']}')")
    print()
    print("Voice commands:")
    for action, phrases in config["voice_commands"].items():
        print(f"  {action:20s} <- {', '.join(phrases)}")
    print()
    hd_cfg = config.get("settings", {}).get("hum_detector", {})
    if hd_cfg.get("enabled", False):
        print(f"Hum detector: enabled (action={hd_cfg.get('action', 'next')})")
    else:
        print("Hum detector: disabled")
    print()
    print("Press Ctrl+C to quit.")
    print("-" * 55)


def run_main(config_path: str) -> None:
    config = load_config(config_path)
    print_banner(config)

    def _on_dispatch_feedback(event: dict) -> None:
        status = event.get("status", "unknown")
        action = event.get("action", "")
        reason = event.get("reason")
        if status == "sent":
            print(f"  [feedback] action={action} status=sent latency_ms={event.get('latency_ms', 0)}")
        else:
            print(f"  [feedback] action={action} status={status} reason={reason}")

    router = CommandRouter(config, on_feedback=_on_dispatch_feedback)
    settings = config.get("settings", {})
    overlay = OverlayPresenter.create_default(logger=lambda msg: print(msg))
    overlay.start()

    def _on_overlay_event(event: dict) -> None:
        event_type = str(event.get("event_type", "")).strip().lower()
        sequence = event.get("sequence")
        occurred_at = event.get("timestamp")
        if event_type == "hum":
            overlay.publish_hum(occurred_at=occurred_at, sequence=sequence)
            return
        if event_type == "word":
            text = str(event.get("display_text", "")).strip()
            if text:
                overlay.publish_word(text, occurred_at=occurred_at, sequence=sequence)

    def _on_command_overlay_and_route(cmd) -> None:
        raw_text = str(getattr(cmd, "raw_text", "")).strip()
        if raw_text == "[hum]":
            overlay.publish_hum()
        elif raw_text:
            tokens = [w for w in raw_text.split() if w.strip()]
            if tokens:
                overlay.publish_word(tokens[-1].strip().lower())
        router.handle_command(cmd)

    engine = VoiceEngine(
        model_path=settings.get("vosk_model_path", "model"),
        voice_commands=config["voice_commands"],
        confidence_threshold=settings.get("confidence_threshold", 9.7),
        on_command=_on_command_overlay_and_route,
        on_overlay_event=_on_overlay_event,
        settings=settings,
    )

    try:
        engine.start()
    except KeyboardInterrupt:
        print("\n\nShutting down TableNinja. Good luck at the tables!")
    finally:
        router.set_paused(True)
        engine.stop()
        overlay.stop()


def run_playground_mode(config_path: str) -> None:
    run_playground(config_path)
