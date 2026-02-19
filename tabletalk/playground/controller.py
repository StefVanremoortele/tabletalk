"""
playground.py - Interactive playground for microphone, Vosk, and hum tuning.
"""

from __future__ import annotations

import json
import threading
import time
from collections import deque
from dataclasses import dataclass
from typing import Any, Callable, Optional

import numpy as np

from tabletalk.playground.config import (
    GUI_SPECTRUM_BANDS,
    GUI_FEED_LIMIT,
    INPUT_TIMEOUT_SEC,
    add_voice_phrase,
    get_audio_preprocessing_settings,
    get_hum_detector_settings,
    load_config,
    normalize_audio_preprocessing_settings,
    parse_value,
    remove_voice_phrase,
    save_config,
    set_audio_preprocessing_settings,
    set_hum_detector_settings,
    update_config_value,
    validate_audio_preprocessing_settings,
    normalize_hum_detector_settings,
    validate_hum_detector_settings,
    validation_result_to_dict,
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
    reason: str | None = None


@dataclass
class HumTriggerState:
    state: str
    would_fire_action: bool
    action: str
    last_event_at: float
    reason: str | None
    session_id: str


@dataclass
class MonitoringSession:
    session_id: str
    status: str
    started_at: float
    last_update_at: float
    last_status_change_at: float
    input_available: bool


@dataclass
class CapturedWordEntry:
    entry_id: str
    session_id: str
    word: str
    source_timestamp: float
    received_at: float
    sequence: int


@dataclass
class SpectrumBand:
    start_hz: float
    end_hz: float
    energy: float
    normalized_level: float


@dataclass
class SpectrumSnapshot:
    snapshot_id: str
    session_id: str
    captured_at: float
    signal_state: str
    bands: list[SpectrumBand]


class PlaygroundController:
    _HUM_TRIGGER_HOLD_SEC = 1.0

    def __init__(self, config_path: str):
        self._config_path = config_path
        self._config = load_config(config_path)
        self._engine: VoiceEngine | None = None
        self._thread: threading.Thread | None = None
        self._running = False
        self._print_lock = threading.Lock()
        self._state_lock = threading.Lock()

        self._last_level_ts = 0.0
        self._last_audio_monotonic = 0.0
        self._last_level: AudioLevelSample | None = None
        self._last_partial: RecognitionEvent | None = None
        self._last_final: RecognitionEvent | None = None
        self._last_hum: HumEvent | None = None

        session_id = f"session-{int(time.time() * 1000)}"
        now = time.time()
        self._session = MonitoringSession(
            session_id=session_id,
            status="stopped",
            started_at=now,
            last_update_at=now,
            last_status_change_at=now,
            input_available=False,
        )
        self._latest_hum_value = 0.0
        self._latest_mic_value = 0.0
        self._latest_spectrum: SpectrumSnapshot = self._build_empty_spectrum(
            session_id=session_id,
            captured_at=now,
            signal_state="no_signal",
        )
        hum_settings = get_hum_detector_settings(self._config)
        initial_state = "inactive" if not bool(hum_settings.get("enabled", False)) else "listening_no_trigger"
        self._hum_trigger_state = HumTriggerState(
            state=initial_state,
            would_fire_action=False,
            action=str(hum_settings.get("action", "next")),
            last_event_at=now,
            reason="hum detector disabled" if initial_state == "inactive" else None,
            session_id=session_id,
        )
        self._captured_words: deque[CapturedWordEntry] = deque(maxlen=GUI_FEED_LIMIT)
        self._word_sequence = 0
        self._paused = False
        self._seen_event_ids: set[str] = set()
        self._update_subscribers: list[Callable[[dict], None]] = []

    @staticmethod
    def _build_empty_spectrum(
        session_id: str, captured_at: float, signal_state: str
    ) -> SpectrumSnapshot:
        max_hz = 8000.0
        step = max_hz / float(GUI_SPECTRUM_BANDS)
        bands: list[SpectrumBand] = []
        for idx in range(GUI_SPECTRUM_BANDS):
            start_hz = idx * step
            bands.append(
                SpectrumBand(
                    start_hz=start_hz,
                    end_hz=start_hz + step,
                    energy=0.0,
                    normalized_level=0.0,
                )
            )
        return SpectrumSnapshot(
            snapshot_id=f"spec-{int(captured_at * 1000)}",
            session_id=session_id,
            captured_at=captured_at,
            signal_state=signal_state,
            bands=bands,
        )

    def _append_feed_entry(self, text: str, source_ts: float | None = None) -> None:
        cleaned = text.strip()
        if not cleaned:
            return
        now = time.time()
        with self._state_lock:
            if self._paused or self._session.status == "paused":
                return
            self._word_sequence += 1
            self._captured_words.append(
                CapturedWordEntry(
                    entry_id=f"{self._session.session_id}-{self._word_sequence}",
                    session_id=self._session.session_id,
                    word=cleaned,
                    source_timestamp=source_ts if source_ts is not None else now,
                    received_at=now,
                    sequence=self._word_sequence,
                )
            )
            self._session.last_update_at = now

    def _log(self, message: str) -> None:
        with self._print_lock:
            print(message)

    @staticmethod
    def _clamp_level(value: float) -> float:
        return max(0.0, min(100.0, value))

    def _to_mic_level(self, rms: float) -> float:
        return self._clamp_level((rms / 3000.0) * 100.0)

    def _to_hum_level(self, rms: float) -> float:
        return self._clamp_level((rms / 1800.0) * 100.0)

    def _notify_update(self, update_type: str) -> None:
        snapshot = {
            "type": update_type,
            "session": self.get_monitoring_session(),
            "hum": self.get_hum_level(),
            "mic": self.get_microphone_level(),
            "hum_state": self.get_hum_trigger_state(),
            "spectrum": self.get_audio_spectrum(),
        }
        for callback in list(self._update_subscribers):
            try:
                callback(snapshot)
            except Exception:
                continue

    def register_monitor_callback(self, callback: Callable[[dict], None]) -> None:
        with self._state_lock:
            self._update_subscribers.append(callback)

    def unregister_monitor_callback(self, callback: Callable[[dict], None]) -> None:
        with self._state_lock:
            self._update_subscribers = [c for c in self._update_subscribers if c is not callback]

    def _set_session_status(self, status: str, input_available: bool | None = None) -> None:
        with self._state_lock:
            self._session.status = status
            self._session.last_update_at = time.time()
            self._session.last_status_change_at = self._session.last_update_at
            if input_available is not None:
                self._session.input_available = input_available
            self._refresh_hum_trigger_state_locked()

    def _refresh_hum_trigger_state_locked(self) -> None:
        hum_settings = get_hum_detector_settings(self._config)
        enabled = bool(hum_settings.get("enabled", False))
        self._hum_trigger_state.action = str(hum_settings.get("action", "next"))
        self._hum_trigger_state.session_id = self._session.session_id
        hold_trigger_state = (
            self._hum_trigger_state.state in {"triggered", "suppressed_by_cooldown"}
            and (time.time() - self._hum_trigger_state.last_event_at) < self._HUM_TRIGGER_HOLD_SEC
        )
        if hold_trigger_state:
            return
        if not enabled:
            self._hum_trigger_state.state = "inactive"
            self._hum_trigger_state.would_fire_action = False
            self._hum_trigger_state.reason = "hum detector disabled"
            return
        if self._session.status == "degraded" or not self._session.input_available:
            self._hum_trigger_state.state = "degraded"
            self._hum_trigger_state.would_fire_action = False
            self._hum_trigger_state.reason = "input unavailable"
            return
        if self._hum_trigger_state.state in {
            "inactive",
            "degraded",
            "triggered",
            "suppressed_by_cooldown",
        }:
            self._hum_trigger_state.state = "listening_no_trigger"
            self._hum_trigger_state.would_fire_action = False
            self._hum_trigger_state.reason = None

    def _update_runtime_health(self) -> None:
        if not self._running:
            return
        now = time.monotonic()
        with self._state_lock:
            if self._last_audio_monotonic <= 0.0:
                return
            stale = (now - self._last_audio_monotonic) > INPUT_TIMEOUT_SEC
            if stale:
                self._session.status = "degraded"
                self._session.input_available = False
                self._latest_spectrum.signal_state = "degraded"
            elif self._session.status in {"starting", "degraded"} and not self._paused:
                self._session.status = "listening"
                self._session.input_available = True
                if self._latest_spectrum.signal_state == "degraded":
                    self._latest_spectrum.signal_state = "low_signal"
            self._refresh_hum_trigger_state_locked()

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
            on_recognized_words=self._on_recognized_words,
            settings=settings,
        )

    def start(self) -> None:
        if self._running:
            return
        self._set_session_status("starting", input_available=False)
        try:
            self._engine = self._build_engine()
        except Exception as exc:
            self._log(f"[playground] failed to initialize engine: {exc}")
            self._running = False
            self._set_session_status("degraded", input_available=False)
            return
        self._thread = threading.Thread(target=self._run_engine, daemon=True)
        self._thread.start()
        self._running = True

    def stop(self) -> None:
        if not self._running or self._engine is None:
            self._set_session_status("stopped", input_available=False)
            return
        self._engine.stop()
        if self._thread is not None:
            self._thread.join(timeout=2.0)
        self._running = False
        self._set_session_status("stopped", input_available=False)

    def _run_engine(self) -> None:
        try:
            if self._engine is not None:
                self._engine.start()
        except Exception as exc:
            self._log(f"[playground] engine error: {exc}")
            self._set_session_status("degraded", input_available=False)

    def pause(self) -> None:
        self._paused = True
        self._set_session_status("paused", input_available=self._session.input_available)
        if self._engine is not None:
            self._engine.pause()
        self._log("[playground] paused listening")
        self._notify_update("paused")

    def resume(self) -> None:
        self._paused = False
        self._set_session_status("listening", input_available=self._session.input_available)
        if self._engine is not None:
            self._engine.resume()
        self._log("[playground] resumed listening")
        self._notify_update("resumed")

    def status(self) -> None:
        paused = self._engine.is_paused() if self._engine else False
        hum_enabled = (
            self._config.get("settings", {}).get("hum_detector", {}).get("enabled", False)
        )
        self._update_runtime_health()
        session = self.get_monitoring_session()
        self._log(
            "[status] "
            f"running={self._running} paused={paused} hum_enabled={hum_enabled} "
            f"session_status={session['status']} input_available={session['input_available']}"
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
        rms = float(event.get("rms", 0.0))
        peak = float(event.get("peak", 0.0))
        gate = "OPEN" if event.get("noise_gate_open") else "CLOSED"
        raw_audio = event.get("raw_audio")
        sample_rate = int(event.get("sample_rate", 16000))
        with self._state_lock:
            self._last_audio_monotonic = now
            self._latest_mic_value = self._to_mic_level(rms)
            self._latest_hum_value = max(self._latest_hum_value * 0.92, self._to_hum_level(rms))
            if self._session.status != "paused":
                self._session.status = "listening"
            self._session.input_available = True
            self._session.last_update_at = time.time()
            self._latest_spectrum = self._compute_spectrum_snapshot_locked(
                raw_audio=raw_audio,
                sample_rate=sample_rate,
                rms=rms,
                captured_at=self._session.last_update_at,
            )
            self._refresh_hum_trigger_state_locked()
        self._last_level = AudioLevelSample(
            timestamp=event.get("timestamp", time.time()),
            rms=rms,
            peak=peak,
            noise_gate_open=gate == "OPEN",
        )
        self._log(f"[level] rms={rms:.1f} peak={peak:.1f} gate={gate}")
        self._notify_update("audio-level")

    def _compute_spectrum_snapshot_locked(
        self, raw_audio: Any, sample_rate: int, rms: float, captured_at: float
    ) -> SpectrumSnapshot:
        if not isinstance(raw_audio, (bytes, bytearray)):
            signal_state = "no_signal" if rms < 5.0 else "low_signal"
            empty = self._build_empty_spectrum(
                session_id=self._session.session_id,
                captured_at=captured_at,
                signal_state=signal_state,
            )
            return empty
        samples = np.frombuffer(raw_audio, dtype=np.int16).astype(np.float64)
        if len(samples) == 0:
            return self._build_empty_spectrum(
                session_id=self._session.session_id,
                captured_at=captured_at,
                signal_state="no_signal",
            )
        windowed = samples * np.hanning(len(samples))
        spectrum = np.fft.rfft(windowed)
        mags = np.abs(spectrum)
        freqs = np.fft.rfftfreq(len(windowed), d=1.0 / float(sample_rate))
        max_hz = float(sample_rate) / 2.0
        step = max_hz / float(GUI_SPECTRUM_BANDS)
        bands: list[SpectrumBand] = []
        energies: list[float] = []
        for idx in range(GUI_SPECTRUM_BANDS):
            start_hz = idx * step
            end_hz = start_hz + step
            mask = (freqs >= start_hz) & (freqs < end_hz)
            energy = float(mags[mask].mean()) if np.any(mask) else 0.0
            energies.append(energy)
            bands.append(
                SpectrumBand(
                    start_hz=start_hz,
                    end_hz=end_hz,
                    energy=energy,
                    normalized_level=0.0,
                )
            )
        peak_energy = max(energies) if energies else 0.0
        for idx, band in enumerate(bands):
            normalized = (energies[idx] / peak_energy) * 100.0 if peak_energy > 0.0 else 0.0
            band.normalized_level = max(0.0, min(100.0, normalized))
        if not self._session.input_available:
            signal_state = "degraded"
        elif rms < 2.5:
            signal_state = "no_signal"
        elif rms < 30.0:
            signal_state = "low_signal"
        else:
            signal_state = "active"
        return SpectrumSnapshot(
            snapshot_id=f"spec-{int(captured_at * 1000)}",
            session_id=self._session.session_id,
            captured_at=captured_at,
            signal_state=signal_state,
            bands=bands,
        )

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
        src_ts = float(event.get("timestamp", time.time()))
        now = time.time()
        self._last_final = RecognitionEvent(
            timestamp=src_ts,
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
        self._notify_update("recognition-final")

    def _on_recognized_words(self, event: dict) -> None:
        # Keep recognized-words callback for telemetry hooks, but feed rendering
        # is intentionally command-driven so users see actionable captures.
        event_id = str(event.get("event_id", "")).strip()
        if not event_id:
            sequence = int(event.get("sequence", 0))
            if sequence > 0:
                event_id = f"evt-{sequence}"
            else:
                event_id = f"evt-ts-{int(float(event.get('timestamp', time.time())) * 1000)}"
        with self._state_lock:
            if event_id in self._seen_event_ids:
                return
            self._seen_event_ids.add(event_id)
        self._notify_update("recognized-words")

    def _on_hum(self, event: dict) -> None:
        action = event.get("action", "next")
        now = time.time()
        detected = bool(event.get("detected", True))
        reason = event.get("reason")
        self._last_hum = HumEvent(
            timestamp=event.get("timestamp", now),
            detected=detected,
            action=action,
            reason=reason if isinstance(reason, str) else None,
        )
        with self._state_lock:
            if detected:
                self._latest_hum_value = 100.0
                self._hum_trigger_state.state = "triggered"
                self._hum_trigger_state.would_fire_action = True
                self._hum_trigger_state.reason = None
            else:
                self._hum_trigger_state.state = "suppressed_by_cooldown"
                self._hum_trigger_state.would_fire_action = False
                self._hum_trigger_state.reason = self._last_hum.reason or "cooldown active"
            self._hum_trigger_state.action = str(action)
            self._hum_trigger_state.last_event_at = now
            self._session.last_update_at = now
            self._refresh_hum_trigger_state_locked()
        if detected:
            self._log(f"[hum] detected action={action}")
        else:
            self._log(f"[hum] suppressed reason={self._hum_trigger_state.reason} action={action}")
        self._notify_update("hum")

    def _on_command(self, cmd: VoiceCommand) -> None:
        self._log(f"[command] action={cmd.action} raw={cmd.raw_text!r}")
        rendered = cmd.raw_text.strip() if cmd.raw_text else cmd.action
        self._append_feed_entry(f"[command] {rendered}")
        self._notify_update("command")

    def get_monitoring_session(self) -> dict:
        self._update_runtime_health()
        with self._state_lock:
            return {
                "session_id": self._session.session_id,
                "status": self._session.status,
                "started_at": self._session.started_at,
                "last_update_at": self._session.last_update_at,
                "last_status_change_at": self._session.last_status_change_at,
                "input_available": self._session.input_available,
            }

    def get_hum_level(self) -> dict:
        self._update_runtime_health()
        with self._state_lock:
            return {
                "reading_id": f"hum-{int(self._session.last_update_at * 1000)}",
                "session_id": self._session.session_id,
                "value": self._latest_hum_value,
                "captured_at": self._session.last_update_at,
            }

    def get_microphone_level(self) -> dict:
        self._update_runtime_health()
        with self._state_lock:
            return {
                "reading_id": f"mic-{int(self._session.last_update_at * 1000)}",
                "session_id": self._session.session_id,
                "value": self._latest_mic_value,
                "captured_at": self._session.last_update_at,
            }

    def get_captured_words(self, limit: int = GUI_FEED_LIMIT) -> dict:
        self._update_runtime_health()
        safe_limit = max(1, min(GUI_FEED_LIMIT, int(limit)))
        with self._state_lock:
            entries = list(self._captured_words)[-safe_limit:]
            return {
                "entries": [
                    {
                        "entry_id": item.entry_id,
                        "session_id": item.session_id,
                        "word": item.word,
                        "source_timestamp": item.source_timestamp,
                        "received_at": item.received_at,
                        "sequence": item.sequence,
                    }
                    for item in entries
                ]
            }

    def get_hum_trigger_state(self) -> dict:
        self._update_runtime_health()
        with self._state_lock:
            self._refresh_hum_trigger_state_locked()
            return {
                "state": self._hum_trigger_state.state,
                "would_fire_action": self._hum_trigger_state.would_fire_action,
                "action": self._hum_trigger_state.action,
                "last_event_at": self._hum_trigger_state.last_event_at,
                "reason": self._hum_trigger_state.reason,
                "session_id": self._hum_trigger_state.session_id,
            }

    def get_hum_settings(self) -> dict:
        with self._state_lock:
            return get_hum_detector_settings(self._config)

    def get_audio_preprocessing_settings(self) -> dict:
        with self._state_lock:
            return get_audio_preprocessing_settings(self._config)

    def get_audio_spectrum(self) -> dict:
        self._update_runtime_health()
        with self._state_lock:
            snapshot = self._latest_spectrum
            return {
                "snapshot_id": snapshot.snapshot_id,
                "session_id": snapshot.session_id,
                "captured_at": snapshot.captured_at,
                "signal_state": snapshot.signal_state,
                "bands": [
                    {
                        "start_hz": band.start_hz,
                        "end_hz": band.end_hz,
                        "energy": band.energy,
                        "normalized_level": band.normalized_level,
                    }
                    for band in snapshot.bands
                ],
            }

    def update_hum_settings(self, updates: dict[str, Any]) -> dict:
        with self._state_lock:
            merged = get_hum_detector_settings(self._config)
            merged.update(updates)
            validation = validate_hum_detector_settings(merged, source="apply")
            if validation.is_valid:
                effective = set_hum_detector_settings(
                    self._config, normalize_hum_detector_settings(merged)
                )
                self._refresh_hum_trigger_state_locked()
            else:
                effective = get_hum_detector_settings(self._config)
        return {
            "validation": validation_result_to_dict(validation),
            "effective_settings": effective,
        }

    def apply_hum_settings(self, updates: dict[str, Any] | None = None) -> dict:
        with self._state_lock:
            merged = get_hum_detector_settings(self._config)
            if updates:
                merged.update(updates)
            validation = validate_hum_detector_settings(merged, source="apply")
            if not validation.is_valid:
                return validation_result_to_dict(validation)
            set_hum_detector_settings(self._config, normalize_hum_detector_settings(merged))
            self._refresh_hum_trigger_state_locked()
            running = self._running
        if running:
            self.apply_config()
        self._notify_update("hum-settings-applied")
        return validation_result_to_dict(validation)

    def save_hum_settings(self, updates: dict[str, Any] | None = None) -> dict:
        with self._state_lock:
            merged = get_hum_detector_settings(self._config)
            if updates:
                merged.update(updates)
            validation = validate_hum_detector_settings(merged, source="save")
            if not validation.is_valid:
                return validation_result_to_dict(validation)
            set_hum_detector_settings(self._config, normalize_hum_detector_settings(merged))
        self.save()
        self._notify_update("hum-settings-saved")
        return validation_result_to_dict(validation)

    def apply_audio_preprocessing_settings(self, updates: dict[str, Any] | None = None) -> dict:
        with self._state_lock:
            merged = get_audio_preprocessing_settings(self._config)
            if updates:
                merged.update(updates)
            validation = validate_audio_preprocessing_settings(merged, source="apply")
            if not validation.is_valid:
                return validation_result_to_dict(validation)
            normalized = normalize_audio_preprocessing_settings(merged)
            set_audio_preprocessing_settings(self._config, normalized)
            running = self._running
        if running:
            self.apply_config()
        self._notify_update("audio-preprocessing-applied")
        return validation_result_to_dict(validation)

    def save_audio_preprocessing_settings(self, updates: dict[str, Any] | None = None) -> dict:
        with self._state_lock:
            merged = get_audio_preprocessing_settings(self._config)
            if updates:
                merged.update(updates)
            validation = validate_audio_preprocessing_settings(merged, source="save")
            if not validation.is_valid:
                return validation_result_to_dict(validation)
            normalized = normalize_audio_preprocessing_settings(merged)
            set_audio_preprocessing_settings(self._config, normalized)
        self.save()
        self._notify_update("audio-preprocessing-saved")
        return validation_result_to_dict(validation)

    def update_monitoring_status(self, status: str) -> dict:
        if status not in {"starting", "listening", "paused", "degraded", "stopped"}:
            raise ValueError(f"unsupported status: {status}")
        input_available = None
        if status in {"listening", "paused"}:
            input_available = True
        elif status in {"degraded", "stopped", "starting"}:
            input_available = False
        self._set_session_status(status, input_available=input_available)
        self._paused = status == "paused"
        self._notify_update("status")
        return self.get_monitoring_session()

    def pause_session(self) -> dict:
        self.pause()
        return self.get_monitoring_session()

    def resume_session(self) -> dict:
        self.resume()
        return self.get_monitoring_session()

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
    try:
        from tabletalk.playground.gui import run_playground_gui

        run_playground_gui(controller)
    except Exception as exc:
        controller._log(f"[playground] GUI unavailable ({exc}); falling back to CLI")
        controller.run_cli()
