"""
TableNinja - Voice-Controlled Poker Assistant

Listens for voice commands and sends the corresponding keystrokes
to the active poker platform (GGPoker, PokerStars, Unibet, CoinPoker).
"""

import json
import os
import sys

from command_router import CommandRouter
from voice_engine import VoiceEngine

CONFIG_FILE = "config.json"


def load_config() -> dict:
    config_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), CONFIG_FILE)
    if not os.path.exists(config_path):
        print(f"ERROR: Config file not found: {config_path}")
        sys.exit(1)
    with open(config_path, "r") as f:
        return json.load(f)


def print_banner(config: dict):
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


def main():
    config = load_config()
    print_banner(config)

    router = CommandRouter(config)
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
        engine.stop()


if __name__ == "__main__":
    main()
