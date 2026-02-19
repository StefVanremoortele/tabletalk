"""
command_router.py - Routes voice commands to selected windows and returns dispatch metadata.
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from datetime import datetime
from typing import Callable

from tabletalk.recognition.engine import VoiceCommand
from tabletalk.routing import key_sender, window_detector


@dataclass
class DispatchResult:
    status: str
    reason: str | None
    window_id: int | None
    action: str
    keystroke: str | None
    latency_ms: int

    def to_dict(self) -> dict:
        return {
            "status": self.status,
            "reason": self.reason,
            "window_id": str(self.window_id) if self.window_id is not None else None,
            "action": self.action,
            "keystroke": self.keystroke,
            "latency_ms": self.latency_ms,
        }


class CommandRouter:
    """Routes parsed voice commands to the selected poker platform window."""

    def __init__(
        self,
        config: dict,
        safe_mode: bool = False,
        on_feedback: Callable[[dict], None] | None = None,
    ):
        self.platforms = config["platforms"]
        self.safe_mode = safe_mode
        self._on_feedback = on_feedback
        self._selected_window_id: int | None = None
        self._selected_platform_key: str | None = None
        self._paused = False

    def set_target_window(self, window_id: int, platform_key: str) -> None:
        self._selected_window_id = int(window_id)
        self._selected_platform_key = platform_key

    def clear_target_window(self) -> None:
        self._selected_window_id = None
        self._selected_platform_key = None

    def set_paused(self, paused: bool) -> None:
        self._paused = paused

    def handle_command(self, cmd: VoiceCommand) -> dict:
        """Handle a recognized command and return a dispatch result."""
        started = time.monotonic()

        if self.safe_mode:
            return self._finish(
                DispatchResult(
                    status="ignored",
                    reason="safe_mode",
                    window_id=self._selected_window_id,
                    action=cmd.action,
                    keystroke=None,
                    latency_ms=0,
                ),
                cmd,
                started,
            )

        if self._paused:
            return self._finish(
                DispatchResult(
                    status="ignored",
                    reason="listening_paused",
                    window_id=self._selected_window_id,
                    action=cmd.action,
                    keystroke=None,
                    latency_ms=0,
                ),
                cmd,
                started,
            )

        target = self._resolve_selected_target()
        if target is None:
            return self._finish(
                DispatchResult(
                    status="ignored",
                    reason="no_selected_target",
                    window_id=None,
                    action=cmd.action,
                    keystroke=None,
                    latency_ms=0,
                ),
                cmd,
                started,
            )

        window_id, platform_key, platform_cfg = target
        key_string = platform_cfg.get("keybindings", {}).get(cmd.action)
        if key_string is None:
            return self._finish(
                DispatchResult(
                    status="ignored",
                    reason="unmapped_action",
                    window_id=window_id,
                    action=cmd.action,
                    keystroke=None,
                    latency_ms=0,
                ),
                cmd,
                started,
            )

        if cmd.action == "raise" and cmd.amount is not None:
            self._handle_bet_sizing(window_id, key_string, platform_cfg, cmd.amount)
        else:
            key_sender.send_keybinding_to_window(window_id, key_string)

        return self._finish(
            DispatchResult(
                status="sent",
                reason=None,
                window_id=window_id,
                action=cmd.action,
                keystroke=key_string,
                latency_ms=0,
            ),
            cmd,
            started,
            platform_key=platform_key,
        )

    def _finish(
        self,
        result: DispatchResult,
        cmd: VoiceCommand,
        started: float,
        platform_key: str | None = None,
    ) -> dict:
        result.latency_ms = int((time.monotonic() - started) * 1000)
        payload = result.to_dict()
        payload["raw_text"] = cmd.raw_text
        payload["timestamp"] = _timestamp()
        if platform_key:
            payload["platform"] = platform_key

        if result.status == "sent":
            print(
                f"  [{payload['timestamp']}] [{platform_key}] {cmd.action.upper()} -> sent '{result.keystroke}'"
            )
        else:
            print(
                f"  [{payload['timestamp']}] Heard '{cmd.raw_text}' -> {cmd.action} ignored ({result.reason})"
            )

        if self._on_feedback:
            self._on_feedback(payload)
        return payload

    def _resolve_selected_target(self) -> tuple[int, str, dict] | None:
        if self._selected_window_id is not None and self._selected_platform_key is not None:
            platform_cfg = self.platforms.get(self._selected_platform_key)
            if platform_cfg and window_detector.is_window_available(self._selected_window_id):
                return (self._selected_window_id, self._selected_platform_key, platform_cfg)

        active_platform = window_detector.get_active_platform(self.platforms)
        if active_platform is None:
            return None

        platform_cfg = self.platforms[active_platform]
        title_contains = platform_cfg.get("window_title_contains", "")
        hwnd = window_detector.find_window_by_title(title_contains) if title_contains else None
        if hwnd is None or not window_detector.is_window_available(hwnd):
            return None

        self.set_target_window(hwnd, active_platform)
        return (hwnd, active_platform, platform_cfg)

    def _handle_bet_sizing(
        self,
        window_id: int,
        raise_key: str,
        platform_cfg: dict,
        amount: int,
    ) -> None:
        keybindings = platform_cfg.get("keybindings", {})
        bet_focus_key = keybindings.get("bet_field_focus")
        if bet_focus_key:
            key_sender.send_keybinding_to_window(window_id, bet_focus_key)
            time.sleep(0.05)

        key_sender.send_keybinding_to_window(window_id, "ctrl+a")
        key_sender.type_number(amount)
        time.sleep(0.05)
        key_sender.send_keybinding_to_window(window_id, raise_key)


class NoOpCommandRouter(CommandRouter):
    """Command router that never sends keystrokes (playground safe mode)."""

    def __init__(self, config: dict, on_feedback: Callable[[dict], None] | None = None):
        super().__init__(config=config, safe_mode=True, on_feedback=on_feedback)


def _timestamp() -> str:
    return datetime.now().strftime("%H:%M:%S")