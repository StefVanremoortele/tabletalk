"""
gui.py - Tkinter GUI for playground audio diagnostics.
"""

from __future__ import annotations

import tkinter as tk
from dataclasses import dataclass
from tkinter import ttk
from typing import TYPE_CHECKING

from tabletalk.playground.config import (
    GUI_FEED_LIMIT,
    GUI_REFRESH_MS,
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
        self._root.geometry("760x520")
        self._root.minsize(640, 420)
        self._root.protocol("WM_DELETE_WINDOW", self._on_close)

        self._display_hum = 0.0
        self._display_mic = 0.0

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

        meter_frame.columnconfigure(1, weight=1)

        feed_frame = ttk.LabelFrame(root_frame, text="Captured Words", padding=10)
        feed_frame.pack(fill=tk.BOTH, expand=True)

        self._words_list = tk.Listbox(feed_frame, activestyle="none")
        self._words_list.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)
        scroll = ttk.Scrollbar(feed_frame, orient=tk.VERTICAL, command=self._words_list.yview)
        scroll.pack(fill=tk.Y, side=tk.RIGHT)
        self._words_list.configure(yscrollcommand=scroll.set)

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

    def _tick(self) -> None:
        session = self._controller.get_monitoring_session()
        hum = self._controller.get_hum_level()
        mic = self._controller.get_microphone_level()
        words = self._controller.get_captured_words(limit=GUI_FEED_LIMIT)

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

        self._render_words(words.get("entries", []))
        self._root.after(GUI_REFRESH_MS, self._tick)

    def run(self) -> None:
        self._controller.start()
        self._tick()
        self._root.mainloop()


def run_playground_gui(controller: PlaygroundController) -> None:
    gui = PlaygroundMonitorGUI(controller)
    gui.run()
