"""
app.py - Application entrypoint wiring.
"""

from __future__ import annotations

from tabletalk.config.loader import load_config
from tabletalk.playground.controller import run_playground
from tabletalk.recognition.engine import VoiceEngine
from tabletalk.routing.command_router import CommandRouter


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

    engine = VoiceEngine(
        model_path=settings.get("vosk_model_path", "model"),
        voice_commands=config["voice_commands"],
        confidence_threshold=settings.get("confidence_threshold", 9.7),
        on_command=router.handle_command,
        settings=settings,
    )

    try:
        engine.start()
    except KeyboardInterrupt:
        print("\n\nShutting down TableNinja. Good luck at the tables!")
        router.set_paused(True)
        engine.stop()


def run_playground_mode(config_path: str) -> None:
    run_playground(config_path)
