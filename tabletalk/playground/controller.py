"""
playground.py - Interactive playground for microphone, Vosk, and hum tuning.
"""

from __future__ import annotations

import json
import threading
import time
from dataclasses import dataclass
from typing import Any, Optional

from tabletalk.playground.config import (
    add_voice_phrase,
    load_config,
    parse_value,
    remove_voice_phrase,
    save_config,
    update_config_value,
)
from tabletalk.recognition.engine import VoiceCommand, VoiceEngine


@dataclass
class AudioLevelSample:
    timestamp: float
    rms: float
    peak: float
    noise_gate_open: bool


@dataclass
class RecognitionEvent:
    timestamp: float
    event_type: str
    text: str
    matched_action: Optional[str]
    confidence: Optional[float]


@dataclass
class HumEvent:
    timestamp: float
    detected: bool
    action: str


class PlaygroundController:
    def __init__(self, config_path: str):
        self._config_path = config_path
        self._config = load_config(config_path)
        self._engine: VoiceEngine | None = None
        self._thread: threading.Thread | None = None
        self._running = False
        self._print_lock = threading.Lock()
        self._last_level_ts = 0.0
        self._last_level: AudioLevelSample | None = None
        self._last_partial: RecognitionEvent | None = None
        self._last_final: RecognitionEvent | None = None
        self._last_hum: HumEvent | None = None

    def _log(self, message: str) -> None:
        with self._print_lock:
            print(message)

    def _build_engine(self) -> VoiceEngine:
        settings = self._config.get("settings", {})
        return VoiceEngine(
            model_path=settings.get("vosk_model_path", "model"),
            voice_commands=self._config.get("voice_commands", {}),
            confidence_threshold=settings.get("confidence_threshold", 0.7),
            on_command=self._on_command,
            on_partial=self._on_partial,
            on_final=self._on_final,
            on_hum=self._on_hum,
            on_audio_level=self._on_audio_level,
            settings=settings,
        )

    def start(self) -> None:
        if self._running:
            return
        try:
            self._engine = self._build_engine()
        except Exception as exc:
            self._log(f"[playground] failed to initialize engine: {exc}")
            self._running = False
            return
        self._thread = threading.Thread(target=self._run_engine, daemon=True)
        self._thread.start()
        self._running = True

    def stop(self) -> None:
        if not self._running or self._engine is None:
            return
        self._engine.stop()
        if self._thread is not None:
            self._thread.join(timeout=2.0)
        self._running = False

    def _run_engine(self) -> None:
        try:
            if self._engine is not None:
                self._engine.start()
        except Exception as exc:
            self._log(f"[playground] engine error: {exc}")

    def pause(self) -> None:
        if self._engine is not None:
            self._engine.pause()
            self._log("[playground] paused listening")

    def resume(self) -> None:
        if self._engine is not None:
            self._engine.resume()
            self._log("[playground] resumed listening")

    def status(self) -> None:
        paused = self._engine.is_paused() if self._engine else False
        hum_enabled = (
            self._config.get("settings", {}).get("hum_detector", {}).get("enabled", False)
        )
        self._log(
            f"[status] running={self._running} paused={paused} hum_enabled={hum_enabled}"
        )

    def apply_config(self) -> None:
        self._log("[playground] applying config and restarting engine")
        self.stop()
        self.start()

    def save(self) -> None:
        save_config(self._config_path, self._config)
        self._log(f"[playground] saved config to {self._config_path}")

    def set_value(self, path: str, raw_value: str) -> None:
        value = parse_value(raw_value)
        update_config_value(self._config, path, value)
        self._log(f"[config] set {path} = {value!r}")

    def show_value(self, path: str | None = None) -> None:
        if path is None:
            self._log(json.dumps(self._config, indent=2))
            return
        cursor: Any = self._config
        for part in path.split("."):
            if isinstance(cursor, dict) and part in cursor:
                cursor = cursor[part]
            else:
                self._log(f"[config] path not found: {path}")
                return
        self._log(json.dumps(cursor, indent=2))

    def add_phrase(self, action: str, phrase: str) -> None:
        add_voice_phrase(self._config, action, phrase)
        self._log(f"[config] added phrase '{phrase}' to action '{action}'")

    def remove_phrase(self, action: str, phrase: str) -> None:
        removed = remove_voice_phrase(self._config, action, phrase)
        if removed:
            self._log(f"[config] removed phrase '{phrase}' from action '{action}'")
        else:
            self._log(f"[config] phrase '{phrase}' not found for action '{action}'")

    def _on_audio_level(self, event: dict) -> None:
        now = time.monotonic()
        if now - self._last_level_ts < 0.1:
            return
        self._last_level_ts = now
        rms = event.get("rms", 0.0)
        peak = event.get("peak", 0.0)
        gate = "OPEN" if event.get("noise_gate_open") else "CLOSED"
        self._last_level = AudioLevelSample(
            timestamp=event.get("timestamp", time.time()),
            rms=rms,
            peak=peak,
            noise_gate_open=gate == "OPEN",
        )
        self._log(f"[level] rms={rms:.1f} peak={peak:.1f} gate={gate}")

    def _on_partial(self, event: dict) -> None:
        text = event.get("text", "")
        if not text:
            return
        action = event.get("matched_action")
        self._last_partial = RecognitionEvent(
            timestamp=event.get("timestamp", time.time()),
            event_type="partial",
            text=text,
            matched_action=action,
            confidence=None,
        )
        suffix = f" match={action}" if action else ""
        self._log(f"[partial] {text}{suffix}")

    def _on_final(self, event: dict) -> None:
        text = event.get("text", "")
        if not text:
            return
        conf = event.get("confidence")
        action = event.get("matched_action")
        self._last_final = RecognitionEvent(
            timestamp=event.get("timestamp", time.time()),
            event_type="final",
            text=text,
            matched_action=action,
            confidence=conf if isinstance(conf, (int, float)) else None,
        )
        conf_label = "n/a" if conf is None else f"{conf:.2f}"
        suffix = f" match={action}" if action else ""
        self._log(f"[final] {text} conf={conf_label}{suffix}")
        if not action:
            self._log("[ignored] final recognition did not match any mapped action")

    def _on_hum(self, event: dict) -> None:
        action = event.get("action", "next")
        self._last_hum = HumEvent(
            timestamp=event.get("timestamp", time.time()),
            detected=True,
            action=action,
        )
        self._log(f"[hum] detected action={action}")

    def _on_command(self, cmd: VoiceCommand) -> None:
        self._log(f"[command] action={cmd.action} raw={cmd.raw_text!r}")

    def run_cli(self) -> None:
        self.start()
        self._log("[playground] type 'help' for commands")
        try:
            while True:
                try:
                    line = input("> ").strip()
                except EOFError:
                    break
                if not line:
                    continue
                parts = line.split(" ", 2)
                cmd = parts[0].lower()
                if cmd in {"exit", "quit"}:
                    break
                if cmd == "help":
                    self._log(
                        "Commands: status, pause, resume, show [path], "
                        "set <path> <json>, add-phrase <action> <phrase>, "
                        "remove-phrase <action> <phrase>, save, apply, exit"
                    )
                    continue
                if cmd == "status":
                    self.status()
                    continue
                if cmd == "pause":
                    self.pause()
                    continue
                if cmd == "resume":
                    self.resume()
                    continue
                if cmd == "show":
                    path = parts[1] if len(parts) > 1 else None
                    self.show_value(path)
                    continue
                if cmd == "set" and len(parts) == 3:
                    self.set_value(parts[1], parts[2])
                    continue
                if cmd == "add-phrase" and len(parts) == 3:
                    action, phrase = parts[1], parts[2]
                    self.add_phrase(action, phrase)
                    continue
                if cmd == "remove-phrase" and len(parts) == 3:
                    action, phrase = parts[1], parts[2]
                    self.remove_phrase(action, phrase)
                    continue
                if cmd == "save":
                    self.save()
                    continue
                if cmd == "apply":
                    self.save()
                    self.apply_config()
                    continue
                self._log("[playground] unknown command (type 'help')")
        finally:
            self.stop()


def run_playground(config_path: str) -> None:
    controller = PlaygroundController(config_path)
    controller.run_cli()
