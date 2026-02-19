"""
hum_detector.py - Audio-based hum/grunt detector using RMS band detection.

Detects voiced non-speech sounds (hums, grunts, "mhm") by checking whether
audio energy falls within a characteristic RMS band — louder than background
noise but quieter than speech. Runs in parallel with Vosk speech recognition
to catch sounds that Vosk's constrained grammar cannot match.
"""

from __future__ import annotations

import time

import numpy as np


class HumDetector:
    """Detects voiced hums/grunts using RMS band detection."""

    def __init__(
        self,
        sample_rate: int = 16000,
        min_duration: float = 0.3,
        max_duration: float = 2.0,
        cooldown: float = 2.0,
        voicing_ratio: float = 0.6,
        rms_threshold: float = 50.0,
        rms_max: float = 200.0,
        debug: bool = False,
    ):
        self.sample_rate = sample_rate
        self.debug = debug
        self.min_duration = min_duration
        self.max_duration = max_duration
        self.cooldown = cooldown
        self.voicing_ratio = voicing_ratio
        self.rms_threshold = rms_threshold
        self.rms_max = rms_max

        # State machine
        self._voiced_blocks: int = 0
        self._total_blocks: int = 0
        self._tracking: bool = False
        self._last_trigger_time: float = 0.0
        self.last_outcome: str | None = None
        self.last_cooldown_remaining: float = 0.0

        # Block duration (set dynamically from first process() call)
        self._block_duration: float = 0.0

    def process(self, audio_bytes: bytes) -> bool:
        """Process an audio block. Returns True when a hum is detected.

        A hum is detected when: a segment of blocks in the RMS hum band ends
        (silence or loud speech follows), the segment duration is within
        [min_duration, max_duration], and the voicing ratio exceeds the threshold.
        """
        self.last_outcome = None
        self.last_cooldown_remaining = 0.0
        samples = np.frombuffer(audio_bytes, dtype=np.int16).astype(np.float64)

        # Calculate block duration from sample count
        if self._block_duration == 0.0 and len(samples) > 0:
            self._block_duration = len(samples) / self.sample_rate

        # RMS band check: too quiet = silence, too loud = speech (not a hum)
        rms = np.sqrt(np.mean(samples ** 2))
        in_hum_band = self.rms_threshold <= rms <= self.rms_max
        if self.debug:
            if rms < self.rms_threshold:
                label = "SILENT"
            elif rms > self.rms_max:
                label = "LOUD (speech?)"
            else:
                label = "hum-band"
            print(f"[hum] rms={rms:.1f} (band={self.rms_threshold}-{self.rms_max}) -> {label}")

        if in_hum_band:
            # Start or continue tracking
            self._tracking = True
            self._voiced_blocks += 1
            self._total_blocks += 1
            if self.debug:
                print(f"[hum] TRACKING voiced_blocks={self._voiced_blocks} total={self._total_blocks}")
            self.last_outcome = "tracking"
            return False

        if not self._tracking:
            self.last_outcome = "idle"
            return False

        # Silence/speech after a hum segment — evaluate using only the
        # tracked blocks (don't count this trailing silent block in the ratio)
        duration = self._total_blocks * self._block_duration
        ratio = self._voiced_blocks / self._total_blocks if self._total_blocks > 0 else 0

        # Reset tracking state
        voiced_blocks = self._voiced_blocks
        self._reset_tracking()

        if self.debug:
            print(f"[hum] EVALUATING: duration={duration:.2f}s ({self.min_duration}-{self.max_duration}), "
                  f"ratio={ratio:.2f} (>={self.voicing_ratio}), voiced_blocks={voiced_blocks}")

        # Check constraints
        if voiced_blocks == 0:
            if self.debug:
                print(f"[hum] REJECTED: no voiced blocks")
            self.last_outcome = "no_voiced_blocks"
            return False
        if duration < self.min_duration:
            if self.debug:
                print(f"[hum] REJECTED: too short ({duration:.2f}s < {self.min_duration}s)")
            self.last_outcome = "too_short"
            return False
        if duration > self.max_duration:
            if self.debug:
                print(f"[hum] REJECTED: too long ({duration:.2f}s > {self.max_duration}s)")
            self.last_outcome = "too_long"
            return False
        if ratio < self.voicing_ratio:
            if self.debug:
                print(f"[hum] REJECTED: voicing ratio too low ({ratio:.2f} < {self.voicing_ratio})")
            self.last_outcome = "ratio_low"
            return False

        # Check cooldown
        now = time.monotonic()
        if now - self._last_trigger_time < self.cooldown:
            self.last_outcome = "cooldown"
            self.last_cooldown_remaining = self.cooldown - (now - self._last_trigger_time)
            if self.debug:
                remaining = self.cooldown - (now - self._last_trigger_time)
                print(f"[hum] REJECTED: cooldown ({remaining:.1f}s remaining)")
            return False

        if self.debug:
            print(f"[hum] TRIGGERED!")

        self._last_trigger_time = now
        self.last_outcome = "triggered"
        return True

    def reset(self):
        """Reset all state. Called when Vosk recognizes a speech command."""
        self._reset_tracking()

    def _reset_tracking(self):
        """Reset the tracking state machine."""
        self._voiced_blocks = 0
        self._total_blocks = 0
        self._tracking = False
