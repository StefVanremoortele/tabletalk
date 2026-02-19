"""
command_router.py - Routes voice commands to platform-specific keystrokes.
"""

import time
from datetime import datetime

from tabletalk.routing import key_sender, window_detector
from tabletalk.recognition.engine import VoiceCommand


class CommandRouter:
    """Routes parsed voice commands to the correct keystrokes for the active poker platform."""

    def __init__(self, config: dict, safe_mode: bool = False):
        self.platforms = config["platforms"]
        self.safe_mode = safe_mode

    def handle_command(self, cmd: VoiceCommand):
        """Handle a recognized voice command by sending the appropriate keystroke."""
        if self.safe_mode:
            print(f"  [{_timestamp()}] [playground] {cmd.action.upper()} -> ignored (safe mode)")
            return
        # First try the foreground window
        platform = window_detector.get_active_platform(self.platforms)
        if platform is not None:
            if self._send_to_foreground(platform, cmd):
                return

        # No foreground match (or foreground has no keybinding) — try background windows
        for platform_key, platform_cfg in self.platforms.items():
            match_text = platform_cfg.get("window_title_contains", "")
            if not match_text:
                continue
            key_string = platform_cfg.get("keybindings", {}).get(cmd.action)
            if key_string is None:
                continue
            hwnd = window_detector.find_window_by_title(match_text)
            if hwnd is not None:
                key_sender.send_keybinding_to_window(hwnd, key_string)
                print(f"  [{_timestamp()}] [{platform_key}] {cmd.action.upper()} -> sent '{key_string}' (background)")
                return

        print(f"  [{_timestamp()}] Heard '{cmd.raw_text}' -> {cmd} (no matching window found, ignoring)")

    def _send_to_foreground(self, platform: str, cmd: VoiceCommand) -> bool:
        """Send a command to the foreground platform window.

        Returns True if handled, False if the platform has no keybinding for the action.
        """
        platform_cfg = self.platforms[platform]
        keybindings = platform_cfg["keybindings"]

        key_string = keybindings.get(cmd.action)
        if key_string is None:
            return False

        # Bet sizing: if raise with an amount, type the number first
        if cmd.action == "raise" and cmd.amount is not None:
            self._handle_bet_sizing(platform, keybindings, cmd)
            return True

        # Simple action: send the keybinding
        key_sender.send_keybinding(key_string)
        print(f"  [{_timestamp()}] [{platform}] {cmd.action.upper()} -> sent '{key_string}'")
        return True

    def _handle_bet_sizing(self, platform: str, keybindings: dict, cmd: VoiceCommand):
        """Handle a raise command with a specific bet amount."""
        # 1. Focus the bet input field (if platform has a keybinding for it)
        bet_focus_key = keybindings.get("bet_field_focus")
        if bet_focus_key:
            key_sender.send_keybinding(bet_focus_key)
            time.sleep(0.1)

        # 2. Select all existing text and type the new amount
        key_sender.select_all_and_type(cmd.amount)
        time.sleep(0.1)

        # 3. Press the raise keybinding to confirm
        raise_key = keybindings.get("raise")
        if raise_key:
            key_sender.send_keybinding(raise_key)

        print(f"  [{_timestamp()}] [{platform}] RAISE TO {cmd.amount} -> "
              f"focus '{bet_focus_key}', type {cmd.amount}, confirm '{raise_key}'")


class NoOpCommandRouter(CommandRouter):
    """Command router that never sends keystrokes (playground safe mode)."""

    def __init__(self, config: dict):
        super().__init__(config=config, safe_mode=True)


def _timestamp() -> str:
    return datetime.now().strftime("%H:%M:%S")
