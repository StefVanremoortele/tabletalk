"""
audio_preprocessor.py - Audio preprocessing pipeline for voice recognition.

Applies band-pass filtering, noise gating, and peak normalization to raw
microphone audio before it reaches the Vosk recognizer.
"""

from __future__ import annotations

import numpy as np
from scipy.signal import butter, lfilter, lfilter_zi


class AudioPreprocessor:
    """Three-stage audio preprocessing: band-pass filter, noise gate, normalize."""

    def __init__(
        self,
        sample_rate: int = 16000,
        lowcut: float = 300.0,
        highcut: float = 3000.0,
        order: int = 4,
        noise_gate_threshold_rms: float = 500.0,
        normalize_target_peak: float = 20000.0,
    ):
        self.sample_rate = sample_rate
        self.noise_gate_threshold_rms = noise_gate_threshold_rms
        self.normalize_target_peak = normalize_target_peak

        # Design Butterworth band-pass filter
        nyquist = sample_rate / 2.0
        low = lowcut / nyquist
        high = highcut / nyquist
        self._b, self._a = butter(order, [low, high], btype="band")

        # Initial filter state for seamless block-to-block filtering
        self._zi = lfilter_zi(self._b, self._a) * 0.0

    def reset(self):
        """Reinitialize filter state (call when recognizer resets)."""
        self._zi = lfilter_zi(self._b, self._a) * 0.0

    def process(self, audio_bytes: bytes) -> bytes:
        """Run the full preprocessing pipeline on a block of int16 audio."""
        # Decode int16 bytes to float64
        samples = np.frombuffer(audio_bytes, dtype=np.int16).astype(np.float64)

        # 1. Band-pass filter (preserves state across blocks)
        filtered, self._zi = lfilter(self._b, self._a, samples, zi=self._zi)

        # 2. Noise gate — silence the block if RMS is below threshold
        rms = np.sqrt(np.mean(filtered ** 2))
        if rms < self.noise_gate_threshold_rms:
            return b"\x00" * len(audio_bytes)

        # 3. Peak normalization
        peak = np.max(np.abs(filtered))
        if peak > 0:
            filtered = filtered * (self.normalize_target_peak / peak)

        # Convert back to int16 bytes
        clipped = np.clip(filtered, -32768, 32767).astype(np.int16)
        return clipped.tobytes()
