"""
gui.py - Tkinter GUI for playground audio diagnostics.
"""

from __future__ import annotations

import tkinter as tk
from dataclasses import dataclass
from tkinter import ttk
from typing import TYPE_CHECKING, Any

from tabletalk.playground.config import (
    GUI_FEED_LIMIT,
    GUI_REFRESH_MS,
    GUI_SPECTRUM_BANDS,
    GUI_SPECTRUM_HEIGHT,
    GUI_SPECTRUM_WIDTH,
    METER_SMOOTHING_ALPHA,
)

if TYPE_CHECKING:
    from tabletalk.playground.controller import PlaygroundController


@dataclass
class HumLevelReading:
    value: float
    captured_at: float


@dataclass
class MicrophoneLevelReading:
    value: float
    captured_at: float


@dataclass
class CapturedWordEntry:
    sequence: int
    word: str
    received_at: float
    source_timestamp: float


class PlaygroundMonitorGUI:
    def __init__(self, controller: PlaygroundController):
        self._controller = controller
        self._root = tk.Tk()
        self._root.title("TableTalk Playground Monitor")
        self._root.state("zoomed")
        self._root.geometry("1120x760")
        self._root.minsize(900, 620)
        self._root.protocol("WM_DELETE_WINDOW", self._on_close)

        self._display_hum = 0.0
        self._display_mic = 0.0

        self._hum_enabled_var = tk.BooleanVar(value=False)
        self._hum_action_var = tk.StringVar(value="next")
        self._hum_min_duration_var = tk.StringVar(value="0.1")
        self._hum_max_duration_var = tk.StringVar(value="1.0")
        self._hum_cooldown_var = tk.StringVar(value="0.5")
        self._hum_rms_threshold_var = tk.StringVar(value="100")
        self._hum_rms_max_var = tk.StringVar(value="1000")
        self._hum_debug_var = tk.BooleanVar(value=False)

        self._ap_filter_lowcut_var = tk.StringVar(value="300.0")
        self._ap_filter_highcut_var = tk.StringVar(value="3000.0")
        self._ap_filter_order_var = tk.StringVar(value="4")
        self._ap_noise_gate_threshold_var = tk.StringVar(value="50.0")
        self._ap_normalize_target_peak_var = tk.StringVar(value="20000.0")

        self._hum_settings_initialized = False
        self._audio_settings_initialized = False

        self._build_layout()

    def _build_layout(self) -> None:
        root_frame = ttk.Frame(self._root, padding=12)
        root_frame.pack(fill=tk.BOTH, expand=True)

        top = ttk.Frame(root_frame)
        top.pack(fill=tk.X)
        self._status_label = ttk.Label(top, text="Status: starting", foreground="#555")
        self._status_label.pack(side=tk.LEFT)
        self._updated_label = ttk.Label(top, text="Last update: n/a")
        self._updated_label.pack(side=tk.RIGHT)

        meter_frame = ttk.LabelFrame(root_frame, text="Live Audio", padding=10)
        meter_frame.pack(fill=tk.X, pady=(12, 10))

        ttk.Label(meter_frame, text="Hum Noise").grid(row=0, column=0, sticky=tk.W)
        self._hum_meter = ttk.Progressbar(
            meter_frame, orient=tk.HORIZONTAL, mode="determinate", maximum=100
        )
        self._hum_meter.grid(row=0, column=1, sticky=tk.EW, padx=(8, 8))
        self._hum_value = ttk.Label(meter_frame, text="0.0")
        self._hum_value.grid(row=0, column=2, sticky=tk.E)

        ttk.Label(meter_frame, text="Microphone").grid(row=1, column=0, sticky=tk.W)
        self._mic_meter = ttk.Progressbar(
            meter_frame, orient=tk.HORIZONTAL, mode="determinate", maximum=100
        )
        self._mic_meter.grid(row=1, column=1, sticky=tk.EW, padx=(8, 8), pady=(8, 0))
        self._mic_value = ttk.Label(meter_frame, text="0.0")
        self._mic_value.grid(row=1, column=2, sticky=tk.E, pady=(8, 0))

        ttk.Label(meter_frame, text="Spectrum").grid(row=2, column=0, sticky=tk.NW, pady=(10, 0))
        spectrum_frame = ttk.Frame(meter_frame)
        spectrum_frame.grid(row=2, column=1, columnspan=2, sticky=tk.EW, padx=(8, 0), pady=(10, 0))
        self._spectrum_canvas = tk.Canvas(
            spectrum_frame,
            width=GUI_SPECTRUM_WIDTH,
            height=GUI_SPECTRUM_HEIGHT,
            bg="#0f172a",
            highlightthickness=1,
            highlightbackground="#334155",
        )
        self._spectrum_canvas.pack(fill=tk.X)
        self._spectrum_state_label = ttk.Label(spectrum_frame, text="Spectrum state: no_signal")
        self._spectrum_state_label.pack(anchor=tk.W, pady=(4, 0))

        meter_frame.columnconfigure(1, weight=1)

        settings_container = ttk.Frame(root_frame)
        settings_container.pack(fill=tk.X, pady=(0, 10))

        settings_frame = ttk.LabelFrame(settings_container, text="Hum Detector Controls", padding=10)
        settings_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 6))

        ttk.Checkbutton(settings_frame, text="Enabled", variable=self._hum_enabled_var).grid(
            row=0, column=0, sticky=tk.W
        )
        ttk.Checkbutton(settings_frame, text="Debug", variable=self._hum_debug_var).grid(
            row=0, column=1, sticky=tk.W, padx=(8, 0)
        )

        ttk.Label(settings_frame, text="Action").grid(row=1, column=0, sticky=tk.W, pady=(8, 0))
        ttk.Entry(settings_frame, textvariable=self._hum_action_var, width=18).grid(
            row=1, column=1, sticky=tk.W, pady=(8, 0)
        )

        ttk.Label(settings_frame, text="Min Duration").grid(row=2, column=0, sticky=tk.W, pady=(8, 0))
        ttk.Entry(settings_frame, textvariable=self._hum_min_duration_var, width=12).grid(
            row=2, column=1, sticky=tk.W, pady=(8, 0)
        )

        ttk.Label(settings_frame, text="Max Duration").grid(row=2, column=2, sticky=tk.W, pady=(8, 0))
        ttk.Entry(settings_frame, textvariable=self._hum_max_duration_var, width=12).grid(
            row=2, column=3, sticky=tk.W, pady=(8, 0)
        )

        ttk.Label(settings_frame, text="Cooldown").grid(row=3, column=0, sticky=tk.W, pady=(8, 0))
        ttk.Entry(settings_frame, textvariable=self._hum_cooldown_var, width=12).grid(
            row=3, column=1, sticky=tk.W, pady=(8, 0)
        )

        ttk.Label(settings_frame, text="RMS Threshold").grid(row=3, column=2, sticky=tk.W, pady=(8, 0))
        ttk.Entry(settings_frame, textvariable=self._hum_rms_threshold_var, width=12).grid(
            row=3, column=3, sticky=tk.W, pady=(8, 0)
        )

        ttk.Label(settings_frame, text="RMS Max").grid(row=4, column=0, sticky=tk.W, pady=(8, 0))
        ttk.Entry(settings_frame, textvariable=self._hum_rms_max_var, width=12).grid(
            row=4, column=1, sticky=tk.W, pady=(8, 0)
        )

        hum_button_row = ttk.Frame(settings_frame)
        hum_button_row.grid(row=5, column=0, columnspan=4, sticky=tk.W, pady=(10, 0))
        ttk.Button(hum_button_row, text="Apply Hum Settings", command=self._apply_hum_settings).pack(
            side=tk.LEFT
        )
        ttk.Button(hum_button_row, text="Save Hum Settings", command=self._save_hum_settings).pack(
            side=tk.LEFT, padx=(8, 0)
        )

        self._hum_validation_label = ttk.Label(settings_frame, text="", foreground="#b91c1c")
        self._hum_validation_label.grid(row=6, column=0, columnspan=4, sticky=tk.W, pady=(8, 0))

        audio_settings_frame = ttk.LabelFrame(
            settings_container, text="Audio Preprocessing Controls", padding=10
        )
        audio_settings_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(6, 0))

        ttk.Label(audio_settings_frame, text="Filter Lowcut").grid(row=0, column=0, sticky=tk.W)
        ttk.Entry(audio_settings_frame, textvariable=self._ap_filter_lowcut_var, width=12).grid(
            row=0, column=1, sticky=tk.W
        )

        ttk.Label(audio_settings_frame, text="Filter Highcut").grid(row=0, column=2, sticky=tk.W)
        ttk.Entry(audio_settings_frame, textvariable=self._ap_filter_highcut_var, width=12).grid(
            row=0, column=3, sticky=tk.W
        )

        ttk.Label(audio_settings_frame, text="Filter Order").grid(row=1, column=0, sticky=tk.W, pady=(8, 0))
        ttk.Entry(audio_settings_frame, textvariable=self._ap_filter_order_var, width=12).grid(
            row=1, column=1, sticky=tk.W, pady=(8, 0)
        )

        ttk.Label(audio_settings_frame, text="Noise Gate RMS").grid(row=1, column=2, sticky=tk.W, pady=(8, 0))
        ttk.Entry(audio_settings_frame, textvariable=self._ap_noise_gate_threshold_var, width=12).grid(
            row=1, column=3, sticky=tk.W, pady=(8, 0)
        )

        ttk.Label(audio_settings_frame, text="Normalize Target Peak").grid(
            row=2, column=0, sticky=tk.W, pady=(8, 0)
        )
        ttk.Entry(audio_settings_frame, textvariable=self._ap_normalize_target_peak_var, width=12).grid(
            row=2, column=1, sticky=tk.W, pady=(8, 0)
        )

        audio_button_row = ttk.Frame(audio_settings_frame)
        audio_button_row.grid(row=3, column=0, columnspan=4, sticky=tk.W, pady=(10, 0))
        ttk.Button(
            audio_button_row,
            text="Apply Audio Preprocessing",
            command=self._apply_audio_preprocessing_settings,
        ).pack(side=tk.LEFT)
        ttk.Button(
            audio_button_row,
            text="Save Audio Preprocessing",
            command=self._save_audio_preprocessing_settings,
        ).pack(side=tk.LEFT, padx=(8, 0))

        self._audio_validation_label = ttk.Label(audio_settings_frame, text="", foreground="#b91c1c")
        self._audio_validation_label.grid(row=4, column=0, columnspan=4, sticky=tk.W, pady=(8, 0))

        feed_frame = ttk.LabelFrame(root_frame, text="Captured Words", padding=10)
        feed_frame.pack(fill=tk.BOTH, expand=True)

        words_panel = ttk.Frame(feed_frame)
        words_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        status_panel = ttk.LabelFrame(feed_frame, text="Hum Trigger Status", padding=10)
        status_panel.pack(side=tk.LEFT, fill=tk.Y, padx=(10, 0))

        self._words_list = tk.Listbox(words_panel, activestyle="none")
        self._words_list.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)
        scroll = ttk.Scrollbar(words_panel, orient=tk.VERTICAL, command=self._words_list.yview)
        scroll.pack(fill=tk.Y, side=tk.RIGHT)
        self._words_list.configure(yscrollcommand=scroll.set)

        self._hum_trigger_label = ttk.Label(
            status_panel,
            text="IDLE",
            background="#dbeafe",
            foreground="#1e3a8a",
            padding=(12, 28),
            anchor=tk.CENTER,
            width=18,
        )
        self._hum_trigger_label.pack(fill=tk.BOTH, expand=True)

        controls = ttk.Frame(root_frame)
        controls.pack(fill=tk.X, pady=(10, 0))
        ttk.Button(controls, text="Save Config", command=self._controller.save).pack(
            side=tk.LEFT, padx=(8, 0)
        )
        ttk.Button(controls, text="Quit", command=self._on_close).pack(side=tk.RIGHT)

    def _on_close(self) -> None:
        self._controller.stop()
        self._root.destroy()

    @staticmethod
    def _smooth(prev: float, target: float) -> float:
        return (prev * (1.0 - METER_SMOOTHING_ALPHA)) + (target * METER_SMOOTHING_ALPHA)

    def _set_status(self, status: str, input_available: bool) -> None:
        if status == "paused":
            text = "Status: paused"
            color = "#1d4ed8"
        elif status == "degraded" or not input_available:
            text = "Status: degraded (input missing)"
            color = "#b45309"
        elif status == "listening":
            text = "Status: listening"
            color = "#166534"
        elif status == "stopped":
            text = "Status: stopped"
            color = "#555"
        else:
            text = f"Status: {status}"
            color = "#555"
        self._status_label.configure(text=text, foreground=color)

    def _render_words(self, latest_words: list[dict]) -> None:
        rendered = []
        for item in latest_words:
            rendered.append(
                CapturedWordEntry(
                    sequence=int(item.get("sequence", 0)),
                    word=str(item.get("word", "")),
                    received_at=float(item.get("received_at", 0.0)),
                    source_timestamp=float(item.get("source_timestamp", 0.0)),
                )
            )
        ordered = sorted(rendered, key=lambda w: w.sequence)
        self._words_list.delete(0, tk.END)
        for entry in ordered:
            self._words_list.insert(tk.END, f"#{entry.sequence:04d} {entry.word}")
        if ordered:
            self._words_list.yview_moveto(1.0)

    def _set_hum_trigger_indicator(self, state: dict[str, Any]) -> None:
        status = str(state.get("state", "listening_no_trigger"))
        if status == "triggered":
            text, bg, fg = "HUM DETECTED", "#fee2e2", "#991b1b"
        elif status == "suppressed_by_cooldown":
            text, bg, fg = "COOLDOWN", "#fef3c7", "#92400e"
        elif status == "inactive":
            text, bg, fg = "INACTIVE", "#e5e7eb", "#374151"
        elif status == "degraded":
            text, bg, fg = "DEGRADED", "#fde68a", "#78350f"
        else:
            text, bg, fg = "LISTENING", "#dcfce7", "#166534"
        self._hum_trigger_label.configure(text=text, background=bg, foreground=fg)

    def _set_spectrum_state(self, signal_state: str) -> None:
        palette = {
            "active": ("#166534", "active"),
            "low_signal": ("#92400e", "low signal"),
            "no_signal": ("#334155", "no signal"),
            "degraded": ("#b45309", "degraded"),
        }
        color, label = palette.get(signal_state, ("#334155", signal_state))
        self._spectrum_state_label.configure(text=f"Spectrum state: {label}", foreground=color)

    def _render_spectrum(self, spectrum: dict[str, Any]) -> None:
        bands = spectrum.get("bands", [])
        self._spectrum_canvas.delete("all")
        if not bands:
            self._set_spectrum_state("no_signal")
            return
        width = GUI_SPECTRUM_WIDTH
        height = GUI_SPECTRUM_HEIGHT
        bar_width = width / float(max(1, min(GUI_SPECTRUM_BANDS, len(bands))))
        for idx, band in enumerate(bands[:GUI_SPECTRUM_BANDS]):
            level = float(band.get("normalized_level", 0.0))
            level = max(0.0, min(100.0, level))
            bar_height = (level / 100.0) * (height - 4)
            x0 = idx * bar_width + 1
            x1 = (idx + 1) * bar_width - 1
            y1 = height - 2
            y0 = y1 - bar_height
            if level >= 70:
                fill = "#ef4444"
            elif level >= 35:
                fill = "#f59e0b"
            else:
                fill = "#22c55e"
            self._spectrum_canvas.create_rectangle(x0, y0, x1, y1, fill=fill, outline="")
        signal_state = str(spectrum.get("signal_state", "no_signal"))
        self._set_spectrum_state(signal_state)

    def _apply_hum_settings(self) -> None:
        result = self._controller.apply_hum_settings(self._collect_hum_settings_input())
        self._render_hum_validation_result(result)

    def _save_hum_settings(self) -> None:
        result = self._controller.save_hum_settings(self._collect_hum_settings_input())
        self._render_hum_validation_result(result)

    def _apply_audio_preprocessing_settings(self) -> None:
        result = self._controller.apply_audio_preprocessing_settings(
            self._collect_audio_preprocessing_input()
        )
        self._render_audio_validation_result(result, success_message="Audio preprocessing applied")

    def _save_audio_preprocessing_settings(self) -> None:
        result = self._controller.save_audio_preprocessing_settings(
            self._collect_audio_preprocessing_input()
        )
        self._render_audio_validation_result(result, success_message="Audio preprocessing saved")

    def _render_hum_validation_result(self, result: dict[str, Any]) -> None:
        errors = result.get("errors", [])
        if result.get("is_valid", False):
            self._hum_validation_label.configure(text="Hum settings applied successfully", foreground="#166534")
            return
        if errors:
            message = "; ".join(str(err.get("message", "Validation error")) for err in errors)
        else:
            message = "Validation failed"
        self._hum_validation_label.configure(text=message, foreground="#b91c1c")

    def _render_audio_validation_result(self, result: dict[str, Any], success_message: str) -> None:
        errors = result.get("errors", [])
        if result.get("is_valid", False):
            self._audio_validation_label.configure(text=success_message, foreground="#166534")
            return
        if errors:
            message = "; ".join(str(err.get("message", "Validation error")) for err in errors)
        else:
            message = "Validation failed"
        self._audio_validation_label.configure(text=message, foreground="#b91c1c")

    def _collect_hum_settings_input(self) -> dict[str, Any]:
        return {
            "enabled": bool(self._hum_enabled_var.get()),
            "action": self._hum_action_var.get().strip() or "next",
            "min_duration": self._hum_min_duration_var.get().strip(),
            "max_duration": self._hum_max_duration_var.get().strip(),
            "cooldown": self._hum_cooldown_var.get().strip(),
            "rms_threshold": self._hum_rms_threshold_var.get().strip(),
            "rms_max": self._hum_rms_max_var.get().strip(),
            "debug": bool(self._hum_debug_var.get()),
        }

    def _collect_audio_preprocessing_input(self) -> dict[str, Any]:
        return {
            "filter_lowcut": self._ap_filter_lowcut_var.get().strip(),
            "filter_highcut": self._ap_filter_highcut_var.get().strip(),
            "filter_order": self._ap_filter_order_var.get().strip(),
            "noise_gate_threshold_rms": self._ap_noise_gate_threshold_var.get().strip(),
            "normalize_target_peak": self._ap_normalize_target_peak_var.get().strip(),
        }

    def _load_hum_settings_once(self) -> None:
        if self._hum_settings_initialized:
            return
        settings = self._controller.get_hum_settings()
        self._hum_enabled_var.set(bool(settings.get("enabled", False)))
        self._hum_action_var.set(str(settings.get("action", "next")))
        self._hum_min_duration_var.set(str(settings.get("min_duration", "0.1")))
        self._hum_max_duration_var.set(str(settings.get("max_duration", "1.0")))
        self._hum_cooldown_var.set(str(settings.get("cooldown", "0.5")))
        self._hum_rms_threshold_var.set(str(settings.get("rms_threshold", "100")))
        self._hum_rms_max_var.set(str(settings.get("rms_max", "1000")))
        self._hum_debug_var.set(bool(settings.get("debug", False)))
        self._hum_settings_initialized = True

    def _load_audio_preprocessing_settings_once(self) -> None:
        if self._audio_settings_initialized:
            return
        settings = self._controller.get_audio_preprocessing_settings()
        self._ap_filter_lowcut_var.set(str(settings.get("filter_lowcut", "300.0")))
        self._ap_filter_highcut_var.set(str(settings.get("filter_highcut", "3000.0")))
        self._ap_filter_order_var.set(str(settings.get("filter_order", "4")))
        self._ap_noise_gate_threshold_var.set(
            str(settings.get("noise_gate_threshold_rms", "50.0"))
        )
        self._ap_normalize_target_peak_var.set(
            str(settings.get("normalize_target_peak", "20000.0"))
        )
        self._audio_settings_initialized = True

    def _tick(self) -> None:
        session = self._controller.get_monitoring_session()
        hum = self._controller.get_hum_level()
        mic = self._controller.get_microphone_level()
        words = self._controller.get_captured_words(limit=GUI_FEED_LIMIT)
        hum_state = self._controller.get_hum_trigger_state()
        spectrum = self._controller.get_audio_spectrum()

        self._set_status(session["status"], session["input_available"])
        self._updated_label.configure(
            text=f"Last update: {session.get('last_update_at', 0.0):.2f}"
        )

        self._display_hum = self._smooth(self._display_hum, float(hum["value"]))
        self._display_mic = self._smooth(self._display_mic, float(mic["value"]))

        self._hum_meter["value"] = max(0.0, min(100.0, self._display_hum))
        self._mic_meter["value"] = max(0.0, min(100.0, self._display_mic))
        self._hum_value.configure(text=f"{self._display_hum:.1f}")
        self._mic_value.configure(text=f"{self._display_mic:.1f}")

        self._load_hum_settings_once()
        self._load_audio_preprocessing_settings_once()
        self._set_hum_trigger_indicator(hum_state)
        self._render_spectrum(spectrum)
        self._render_words(words.get("entries", []))
        self._root.after(GUI_REFRESH_MS, self._tick)

    def run(self) -> None:
        self._controller.start()
        self._tick()
        self._root.mainloop()


def run_playground_gui(controller: PlaygroundController) -> None:
    gui = PlaygroundMonitorGUI(controller)
    gui.run()
