"""
voice_engine.py - Vosk offline speech recognition with command parsing.
"""

from __future__ import annotations

import json
import queue
import re
import sys
import time
from collections import deque
from typing import Callable, Optional

import numpy as np
import sounddevice as sd
from vosk import Model, KaldiRecognizer

from tabletalk.audio.preprocessor import AudioPreprocessor
from tabletalk.recognition.hum_detector import HumDetector


class VoiceCommand:
    """Parsed voice command."""

    def __init__(self, action: str, amount: int | None = None, raw_text: str = ""):
        self.action = action
        self.amount = amount
        self.raw_text = raw_text

    def __repr__(self):
        if self.amount is not None:
            return f"VoiceCommand({self.action!r}, amount={self.amount})"
        return f"VoiceCommand({self.action!r})"


class VoiceEngine:
    """Continuous voice recognition engine using Vosk."""

    def __init__(
        self,
        model_path: str,
        voice_commands: dict[str, list[str]],
        confidence_threshold: float = 0.7,
        on_command: Callable[[VoiceCommand], None] | None = None,
        on_partial: Callable[[dict], None] | None = None,
        on_final: Callable[[dict], None] | None = None,
        on_hum: Callable[[dict], None] | None = None,
        on_audio_level: Callable[[dict], None] | None = None,
        on_recognized_words: Callable[[dict], None] | None = None,
        on_state_change: Callable[[dict], None] | None = None,
        on_overlay_event: Callable[[dict], None] | None = None,
        sample_rate: int = 16000,
        settings: dict | None = None,
    ):
        settings = settings or {}
        rec_cfg = settings.get("recognition", {})

        self.model_path = model_path
        self.voice_commands = voice_commands
        self.confidence_threshold = confidence_threshold
        self.on_command = on_command
        self._on_partial_result = on_partial
        self._on_final_result = on_final
        self._on_hum_event = on_hum
        self._on_audio_level = on_audio_level
        self._on_recognized_words = on_recognized_words
        self._on_state_change = on_state_change
        self._on_overlay_event = on_overlay_event
        self.sample_rate = sample_rate
        blocksize = int(rec_cfg.get("blocksize_samples", 1600))
        self._blocksize_samples = blocksize if blocksize > 0 else 1600

        partial_confirms = int(rec_cfg.get("partial_confirmations_required", 2))
        self._partial_confirmations_required = max(1, partial_confirms)

        queue_max_blocks = int(rec_cfg.get("queue_max_blocks", 8))
        self._queue_max_blocks = queue_max_blocks if queue_max_blocks > 0 else 8
        self._drop_oldest_on_overflow = rec_cfg.get("drop_oldest_on_overflow", True)
        self._audio_queue: queue.Queue[tuple[bytes, float]] = queue.Queue(
            maxsize=self._queue_max_blocks
        )

        post_trigger_suppress_ms = float(rec_cfg.get("post_trigger_suppress_ms", 250))
        self._post_trigger_suppress_sec = max(0.0, post_trigger_suppress_ms / 1000.0)
        self._suppress_until_ts = 0.0

        partial_min_chars = int(rec_cfg.get("partial_min_chars", 3))
        self._partial_min_chars = max(1, partial_min_chars)
        self._partial_exact_phrase = rec_cfg.get("partial_exact_phrase", True)

        self._latency_debug = rec_cfg.get("latency_debug", False)
        self._latency_samples_ms: deque[float] = deque(maxlen=100)
        self._dropped_audio_blocks = 0

        self._running = False
        self._last_partial_action: str | None = None
        self._partial_confirm_count: int = 0
        self._last_partial_text: str = ""
        self._paused = False
        self._recognized_event_seq = 0

        # Build a flat lookup: phrase -> action
        self._phrase_to_action: dict[str, str] = {}
        for action, phrases in voice_commands.items():
            for phrase in phrases:
                self._phrase_to_action[phrase.lower()] = action

        # Sort phrases longest-first so "raise to" matches before "raise"
        self._sorted_phrases = sorted(
            self._phrase_to_action.keys(), key=len, reverse=True
        )
        self._phrase_patterns = [
            (phrase, re.compile(rf"(?<!\w){re.escape(phrase)}(?!\w)"))
            for phrase in self._sorted_phrases
        ]

        # Regex for extracting numbers from bet sizing commands
        self._number_pattern = re.compile(r"(\d+)")

        # Init Vosk
        print(f"Loading Vosk model from '{model_path}'...")
        try:
            self._model = Model(model_path)
        except Exception as e:
            print(f"\nERROR: Could not load Vosk model from '{model_path}'.")
            print("Please download a model from https://alphacephei.com/vosk/models")
            print("Recommended: vosk-model-small-en-us-0.15")
            print(f"Extract it to a folder named '{model_path}' in the project directory.")
            raise SystemExit(1) from e
        
        # Build a constrained grammar from the voice commands so Vosk only
        # considers these words, vastly improving accuracy on short commands.
        grammar_words: set[str] = set()
        for phrases in voice_commands.values():
            for phrase in phrases:
                for word in phrase.lower().split():
                    grammar_words.add(word)
        grammar_json = json.dumps(sorted(grammar_words))
        print(f"Vosk grammar: {grammar_json}")

        self._recognizer = KaldiRecognizer(self._model, self.sample_rate, grammar_json)
        # rec.SetMaxAlternatives(10)
        self._recognizer.SetWords(True)
        print("Vosk model loaded.")

        # Audio preprocessor
        ap_cfg = settings.get("audio_preprocessing", {})
        self._preprocessor = AudioPreprocessor(
            sample_rate=self.sample_rate,
            lowcut=ap_cfg.get("filter_lowcut", 300.0),
            highcut=ap_cfg.get("filter_highcut", 3000.0),
            order=ap_cfg.get("filter_order", 4),
            noise_gate_threshold_rms=ap_cfg.get("noise_gate_threshold_rms", 500.0),
            normalize_target_peak=ap_cfg.get("normalize_target_peak", 20000.0),
        )

        # Hum detector (parallel audio-based detection for voiced non-speech)
        hd_cfg = settings.get("hum_detector", {})
        self._hum_enabled = hd_cfg.get("enabled", False)
        self._hum_action = hd_cfg.get("action", "next")
        if self._hum_enabled:
            self._hum_detector = HumDetector(
                sample_rate=self.sample_rate,
                min_duration=hd_cfg.get("min_duration", 0.3),
                max_duration=hd_cfg.get("max_duration", 2.0),
                cooldown=hd_cfg.get("cooldown", 2.0),
                rms_threshold=hd_cfg.get("rms_threshold", 50.0),
                rms_max=hd_cfg.get("rms_max", 200.0),
                debug=hd_cfg.get("debug", False),
            )
        else:
            self._hum_detector = None

    def _audio_callback(self, indata, frames, time_info, status):
        """Called by sounddevice for each audio block."""
        if status:
            print(f"Audio warning: {status}", file=sys.stderr)
        payload = (bytes(indata), time.monotonic())

        try:
            self._audio_queue.put_nowait(payload)
            return
        except queue.Full:
            pass

        if self._drop_oldest_on_overflow:
            try:
                self._audio_queue.get_nowait()
                self._dropped_audio_blocks += 1
            except queue.Empty:
                pass
            try:
                self._audio_queue.put_nowait(payload)
            except queue.Full:
                self._dropped_audio_blocks += 1
        else:
            self._dropped_audio_blocks += 1

    def _parse_command(self, text: str, require_exact_phrase: bool = False) -> VoiceCommand | None:
        """Parse recognized text into a VoiceCommand."""
        text = text.strip().lower()
        if not text:
            return None

        # Try matching against known phrases (longest first), respecting
        # word boundaries so short aliases don't match inside other words.
        for phrase, pattern in self._phrase_patterns:
            if require_exact_phrase:
                if text != phrase:
                    continue
            elif not pattern.search(text):
                continue

            action = self._phrase_to_action[phrase]

            # Extract amount for bet sizing (e.g. "raise to 50")
            amount = None
            if action == "raise":
                match = self._number_pattern.search(text)
                if match:
                    amount = int(match.group(1))

            return VoiceCommand(action=action, amount=amount, raw_text=text)

        return None

    @staticmethod
    def _average_word_confidence(result: dict) -> float | None:
        words = result.get("result", [])
        if not isinstance(words, list):
            return None

        confidences = []
        for word in words:
            if not isinstance(word, dict):
                continue
            conf = word.get("conf")
            if isinstance(conf, (int, float)):
                confidences.append(float(conf))
        if not confidences:
            return None
        return sum(confidences) / len(confidences)

    @staticmethod
    def _percentile(sorted_values: list[float], percentile: float) -> float:
        if not sorted_values:
            return 0.0
        idx = int(round((len(sorted_values) - 1) * percentile))
        return sorted_values[idx]

    def _emit_command(
        self,
        cmd: VoiceCommand,
        source: str,
        chunk_received_ts: float,
        partial_match_ts: float | None = None,
    ) -> bool:
        now = time.monotonic()
        if now < self._suppress_until_ts:
            if self._latency_debug:
                remaining_ms = (self._suppress_until_ts - now) * 1000.0
                print(
                    f"[latency] suppressed action={cmd.action} source={source} "
                    f"remaining_ms={remaining_ms:.1f}"
                )
            return False

        if self.on_command:
            self.on_command(cmd)

        self._suppress_until_ts = now + self._post_trigger_suppress_sec

        if self._latency_debug:
            chunk_to_dispatch_ms = (now - chunk_received_ts) * 1000.0
            self._latency_samples_ms.append(chunk_to_dispatch_ms)
            sorted_samples = sorted(self._latency_samples_ms)
            p50_ms = self._percentile(sorted_samples, 0.50)
            p90_ms = self._percentile(sorted_samples, 0.90)
            details = (
                f"[latency] source={source} action={cmd.action} "
                f"chunk_to_dispatch_ms={chunk_to_dispatch_ms:.1f}"
            )
            if partial_match_ts is not None:
                partial_to_dispatch_ms = (now - partial_match_ts) * 1000.0
                details += f" partial_to_dispatch_ms={partial_to_dispatch_ms:.1f}"
            details += f" rolling_p50_ms={p50_ms:.1f} rolling_p90_ms={p90_ms:.1f}"
            if self._dropped_audio_blocks:
                details += f" dropped_blocks={self._dropped_audio_blocks}"
            print(details)

        return True

    def _process_result(self, result_json: str, chunk_received_ts: float):
        """Process a Vosk recognition result."""
        result = json.loads(result_json)
        text = result.get("text", "")
        if not text:
            return

        avg_conf = self._average_word_confidence(result)
        cmd = self._parse_command(text)
        if self._on_final_result:
            self._on_final_result(
                {
                    "timestamp": time.time(),
                    "text": text,
                    "confidence": avg_conf,
                    "matched_action": cmd.action if cmd else None,
                }
            )
        if self._on_recognized_words:
            words = [token.strip().lower() for token in text.split() if token.strip()]
            if words:
                self._recognized_event_seq += 1
                self._on_recognized_words(
                    {
                        "event_id": f"evt-{self._recognized_event_seq}",
                        "sequence": self._recognized_event_seq,
                        "timestamp": time.time(),
                        "words": words,
                        "text": text,
                        "matched_action": cmd.action if cmd else None,
                    }
                )
                if self._on_overlay_event:
                    self._on_overlay_event(
                        {
                            "event_type": "word",
                            "display_text": words[-1],
                            "timestamp": time.time(),
                            "sequence": self._recognized_event_seq,
                        }
                    )
        if avg_conf is not None and avg_conf < self.confidence_threshold:
            if self._latency_debug:
                print(
                    f"[recognition] ignored low-confidence final result "
                    f"avg_conf={avg_conf:.2f} < threshold={self.confidence_threshold:.2f}"
                )
            return

        if cmd:
            self._emit_command(cmd, source="final", chunk_received_ts=chunk_received_ts)

    def _check_partial_result(self, chunk_received_ts: float) -> bool:
        """Check partial result for a known command. Returns True if found."""
        partial = json.loads(self._recognizer.PartialResult())
        text = partial.get("partial", "")
        if not text:
            return False

        partial_text = text.strip().lower()
        if len(partial_text) < self._partial_min_chars:
            self._last_partial_action = None
            self._partial_confirm_count = 0
            return False

        cmd = self._parse_command(
            partial_text, require_exact_phrase=self._partial_exact_phrase
        )
        if self._on_partial_result and partial_text != self._last_partial_text:
            self._on_partial_result(
                {
                    "timestamp": time.time(),
                    "text": partial_text,
                    "matched_action": cmd.action if cmd else None,
                }
            )
            self._last_partial_text = partial_text
        if cmd:
            partial_match_ts = time.monotonic()
            # Require N consecutive matches (configurable) before firing,
            # so similar-sounding words (call/fold) are less likely to flip.
            if cmd.action == self._last_partial_action:
                self._partial_confirm_count += 1
            else:
                self._last_partial_action = cmd.action
                self._partial_confirm_count = 1

            if self._partial_confirm_count >= self._partial_confirmations_required:
                self._last_partial_action = None
                self._partial_confirm_count = 0
                if self._emit_command(
                    cmd,
                    source="partial",
                    chunk_received_ts=chunk_received_ts,
                    partial_match_ts=partial_match_ts,
                ):
                    # Reset recognizer to discard buffered audio and stop
                    # the same word from being captured repeatedly.
                    self._recognizer.Reset()
                    self._preprocessor.reset()
                    # Drain any queued audio chunks so we start fresh.
                    while not self._audio_queue.empty():
                        try:
                            self._audio_queue.get_nowait()
                        except queue.Empty:
                            break
                    return True
        else:
            self._last_partial_action = None
            self._partial_confirm_count = 0
        return False

    def _fire_hum_command(self, chunk_received_ts: float):
        """Fire a command from the hum detector."""
        cmd = VoiceCommand(action=self._hum_action, raw_text="[hum]")
        if not self._emit_command(cmd, source="hum", chunk_received_ts=chunk_received_ts):
            return
        # Reset everything (same pattern as partial-result command firing)
        self._recognizer.Reset()
        self._preprocessor.reset()
        if self._hum_detector is not None:
            self._hum_detector.reset()
        self._last_partial_action = None
        self._partial_confirm_count = 0
        while not self._audio_queue.empty():
            try:
                self._audio_queue.get_nowait()
            except queue.Empty:
                break

    def pause(self):
        """Pause recognition and command emission."""
        self._paused = True
        if self._on_state_change:
            self._on_state_change({"status": "paused", "timestamp": time.time()})
        self._recognizer.Reset()
        self._preprocessor.reset()
        if self._hum_detector is not None:
            self._hum_detector.reset()
        self._last_partial_action = None
        self._partial_confirm_count = 0
        self._last_partial_text = ""

    def resume(self):
        """Resume recognition and command emission."""
        self._paused = False
        if self._on_state_change:
            self._on_state_change({"status": "listening", "timestamp": time.time()})

    def is_paused(self) -> bool:
        return self._paused

    def start(self):
        """Start listening. Blocks until stop() is called."""
        self._running = True

        device_info = sd.query_devices(kind='input')
        print(f"Microphone: {device_info['name']}")
        print(
            "Recognition settings: "
            f"blocksize={self._blocksize_samples}, "
            f"partial_confirmations={self._partial_confirmations_required}, "
            f"queue_max_blocks={self._queue_max_blocks}"
        )
        print("Listening for commands...\n")

        with sd.RawInputStream(
            samplerate=self.sample_rate,
            blocksize=self._blocksize_samples,
            dtype="int16",
            channels=1,
            callback=self._audio_callback,
        ):
            while self._running:
                raw_data, chunk_received_ts = self._audio_queue.get()
                if not self._running:
                    break
                if self._on_audio_level:
                    samples = np.frombuffer(raw_data, dtype=np.int16).astype(np.float64)
                    if len(samples) > 0:
                        rms = float(np.sqrt(np.mean(samples ** 2)))
                        peak = float(np.max(np.abs(samples)))
                    else:
                        rms = 0.0
                        peak = 0.0
                    noise_gate_open = rms >= float(
                        self._preprocessor.noise_gate_threshold_rms
                    )
                    self._on_audio_level(
                        {
                            "timestamp": time.time(),
                            "rms": rms,
                            "peak": peak,
                            "noise_gate_open": noise_gate_open,
                            "raw_audio": raw_data,
                            "sample_rate": self.sample_rate,
                        }
                    )
                if self._paused:
                    continue

                # Hum detector runs on raw audio (before the 300 Hz high-pass
                # filter, which would strip the fundamental frequency of hums)
                hum_result = False
                if self._hum_detector is not None:
                    hum_result = self._hum_detector.process(raw_data)
                    if hum_result and self._on_hum_event:
                        self._on_hum_event(
                            {
                                "timestamp": time.time(),
                                "detected": True,
                                "action": self._hum_action,
                            }
                        )
                    if hum_result and self._on_overlay_event:
                        self._recognized_event_seq += 1
                        self._on_overlay_event(
                            {
                                "event_type": "hum",
                                "display_text": "hum",
                                "timestamp": time.time(),
                                "sequence": self._recognized_event_seq,
                            }
                        )
                    elif (
                        not hum_result
                        and self._on_hum_event
                        and self._hum_detector.last_outcome == "cooldown"
                    ):
                        self._on_hum_event(
                            {
                                "timestamp": time.time(),
                                "detected": False,
                                "action": self._hum_action,
                                "reason": "cooldown active",
                                "cooldown_remaining": self._hum_detector.last_cooldown_remaining,
                            }
                        )

                data = self._preprocessor.process(raw_data)

                # Skip Vosk when debugging hum detector, so Vosk partials
                # don't reset the hum tracker and don't clutter output.
                if self._hum_detector is not None and self._hum_detector.debug:
                    if hum_result:
                        self._fire_hum_command(chunk_received_ts)
                    continue

                if self._recognizer.AcceptWaveform(data):
                    self._process_result(self._recognizer.Result(), chunk_received_ts)
                    if self._hum_detector is not None:
                        self._hum_detector.reset()
                else:
                    if self._check_partial_result(chunk_received_ts):
                        if self._hum_detector is not None:
                            self._hum_detector.reset()
                    elif hum_result and self._last_partial_action is None:
                        self._fire_hum_command(chunk_received_ts)

    def stop(self):
        """Stop listening."""
        self._running = False
        try:
            self._audio_queue.put_nowait((b"", time.monotonic()))
        except queue.Full:
            pass
