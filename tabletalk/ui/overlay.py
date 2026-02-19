"""Overlay bubble runtime for displaying latest recognized word or hum."""

from __future__ import annotations

import queue
import threading
import time
from dataclasses import dataclass
from typing import Any, Callable, Optional, Protocol


@dataclass(frozen=True)
class OverlayEvent:
    event_id: str
    event_type: str
    display_text: str
    occurred_at: float
    received_at: float
    sequence: int


@dataclass
class OverlayDisplayState:
    state: str
    current_text: str | None
    current_event_id: str | None
    display_started_at: float | None
    fade_started_at: float | None
    hold_until: float | None
    fade_until: float | None
    opacity: float
    anchor_position: str


@dataclass(frozen=True)
class OverlayTimingWindow:
    event_id: str
    hold_duration_seconds: float
    fade_duration_seconds: float
    hold_until: float
    fade_until: float


class OverlayRenderer(Protocol):
    def show(self, text: str, opacity: float) -> None:
        ...

    def hide(self) -> None:
        ...

    def close(self) -> None:
        ...

    def pump(self) -> None:
        ...


class NullOverlayRenderer:
    def show(self, text: str, opacity: float) -> None:
        _ = (text, opacity)

    def hide(self) -> None:
        return

    def close(self) -> None:
        return

    def pump(self) -> None:
        return


class TkOverlayRenderer:
    """Bottom-left translucent rounded text bubble rendered via Tkinter."""

    def __init__(self, bottom_margin: int = 40, left_margin: int = 12):
        import tkinter as tk
        import tkinter.font as tkfont

        self._tk = tk
        self._root = tk.Tk()
        self._root.overrideredirect(True)
        self._root.attributes("-topmost", True)
        self._root.attributes("-alpha", 0.0)

        self._transparent_color = "#010203"
        self._root.configure(bg=self._transparent_color)
        try:
            self._root.wm_attributes("-transparentcolor", self._transparent_color)
        except Exception:
            pass

        self._canvas = tk.Canvas(
            self._root,
            bg=self._transparent_color,
            highlightthickness=0,
            bd=0,
        )
        self._canvas.pack(fill=tk.BOTH, expand=True)
        self._font = tkfont.Font(family="Segoe UI", size=15, weight="bold")
        self._left_margin = left_margin
        self._bottom_margin = bottom_margin
        self._root.withdraw()

    def show(self, text: str, opacity: float) -> None:
        text = text.upper()
        padx = 18
        pady = 10
        radius = 14
        text_w = int(self._font.measure(text))
        text_h = int(self._font.metrics("linespace"))
        width = max(120, text_w + (padx * 2))
        height = text_h + (pady * 2)

        self._canvas.configure(width=width, height=height)
        self._canvas.delete("all")
        self._draw_rounded_rect(0, 0, width, height, radius, fill="#ffffff")
        self._canvas.create_text(
            width / 2,
            height / 2,
            text=text,
            fill="#000000",
            font=self._font,
        )
        self._root.update()

        screen_h = self._root.winfo_screenheight()
        x = max(0, self._left_margin)
        y = max(0, screen_h - height - self._bottom_margin)
        self._root.geometry(f"{width}x{height}+{x}+{y}")
        self._root.attributes("-alpha", max(0.0, min(1.0, float(opacity))))
        self._root.deiconify()
        self._root.update()

    def _draw_rounded_rect(
        self,
        x1: int,
        y1: int,
        x2: int,
        y2: int,
        radius: int,
        fill: str,
    ) -> None:
        r = max(2, min(radius, int((y2 - y1) / 2), int((x2 - x1) / 2)))
        self._canvas.create_rectangle(x1 + r, y1, x2 - r, y2, fill=fill, outline=fill)
        self._canvas.create_rectangle(x1, y1 + r, x2, y2 - r, fill=fill, outline=fill)
        self._canvas.create_oval(x1, y1, x1 + (2 * r), y1 + (2 * r), fill=fill, outline=fill)
        self._canvas.create_oval(x2 - (2 * r), y1, x2, y1 + (2 * r), fill=fill, outline=fill)
        self._canvas.create_oval(x1, y2 - (2 * r), x1 + (2 * r), y2, fill=fill, outline=fill)
        self._canvas.create_oval(x2 - (2 * r), y2 - (2 * r), x2, y2, fill=fill, outline=fill)

    def hide(self) -> None:
        try:
            self._root.attributes("-alpha", 0.0)
            self._root.withdraw()
            self._root.update()
        except Exception:
            pass

    def close(self) -> None:
        try:
            self._root.destroy()
        except Exception:
            pass

    def pump(self) -> None:
        try:
            self._root.update()
        except Exception:
            pass


class OverlayBubble:
    def __init__(
        self,
        hold_duration_seconds: float = 0.5,
        fade_duration_seconds: float = 0.2,
        clock: Callable[[], float] | None = None,
        renderer: OverlayRenderer | None = None,
    ):
        self._clock = clock or time.monotonic
        self._renderer = renderer or NullOverlayRenderer()
        self._hold_duration = max(0.0, float(hold_duration_seconds))
        self._fade_duration = max(0.01, float(fade_duration_seconds))
        self._lock = threading.RLock()

        self._last_sequence = 0
        self._timing: OverlayTimingWindow | None = None
        self._display_state = OverlayDisplayState(
            state="hidden",
            current_text=None,
            current_event_id=None,
            display_started_at=None,
            fade_started_at=None,
            hold_until=None,
            fade_until=None,
            opacity=0.0,
            anchor_position="bottom_left",
        )

    def _next_event_id(self, sequence: int) -> str:
        return f"ovl-{sequence}"

    def _validate_event(self, event_type: str, display_text: str, sequence: int) -> None:
        et = event_type.strip().lower()
        txt = display_text.strip()
        if et not in {"word", "hum"}:
            raise ValueError("event_type must be 'word' or 'hum'")
        if not txt:
            raise ValueError("display_text must be non-empty")
        if et == "hum" and txt.lower() != "hum":
            raise ValueError("hum events must use display_text='hum'")
        if sequence <= 0:
            raise ValueError("sequence must be >= 1")

    def publish_event(
        self,
        event_type: str,
        display_text: str,
        occurred_at: float | None = None,
        sequence: int | None = None,
    ) -> dict[str, Any]:
        now = self._clock()
        with self._lock:
            seq = int(sequence or (self._last_sequence + 1))
            self._validate_event(event_type, display_text, seq)
            if seq <= self._last_sequence:
                return {"accepted": False, "reason": "out_of_order", "last_sequence": self._last_sequence}

            self._last_sequence = seq
            event_id = self._next_event_id(seq)
            received_at = now
            event = OverlayEvent(
                event_id=event_id,
                event_type=event_type.strip().lower(),
                display_text=display_text.strip(),
                occurred_at=float(occurred_at if occurred_at is not None else now),
                received_at=received_at,
                sequence=seq,
            )

            hold_until = received_at + self._hold_duration
            fade_until = hold_until + self._fade_duration
            self._timing = OverlayTimingWindow(
                event_id=event.event_id,
                hold_duration_seconds=self._hold_duration,
                fade_duration_seconds=self._fade_duration,
                hold_until=hold_until,
                fade_until=fade_until,
            )

            self._display_state.state = "visible_hold"
            self._display_state.current_text = event.display_text
            self._display_state.current_event_id = event.event_id
            self._display_state.display_started_at = received_at
            self._display_state.fade_started_at = None
            self._display_state.hold_until = hold_until
            self._display_state.fade_until = fade_until
            self._display_state.opacity = 1.0
            self._renderer.show(event.display_text, 1.0)

            return {
                "accepted": True,
                "event_id": event.event_id,
                "applied_state": self._display_state.state,
                "hold_until": hold_until,
            }

    def tick(self, now: float | None = None) -> dict[str, Any]:
        ts = self._clock() if now is None else float(now)
        with self._lock:
            if self._display_state.state == "hidden" or self._timing is None:
                self._renderer.pump()
                return self.get_state()

            if self._display_state.state == "visible_hold" and ts >= self._timing.hold_until:
                self._display_state.state = "fading"
                self._display_state.fade_started_at = self._timing.hold_until

            if self._display_state.state == "fading":
                fade_span = max(0.01, self._timing.fade_duration_seconds)
                elapsed = max(0.0, ts - self._timing.hold_until)
                progress = min(1.0, elapsed / fade_span)
                self._display_state.opacity = max(0.0, 1.0 - progress)
                if self._display_state.current_text:
                    self._renderer.show(self._display_state.current_text, self._display_state.opacity)
                if ts >= self._timing.fade_until:
                    self._set_hidden_locked()
            self._renderer.pump()
            return self.get_state()

    def _set_hidden_locked(self) -> None:
        self._display_state.state = "hidden"
        self._display_state.current_text = None
        self._display_state.current_event_id = None
        self._display_state.display_started_at = None
        self._display_state.fade_started_at = None
        self._display_state.hold_until = None
        self._display_state.fade_until = None
        self._display_state.opacity = 0.0
        self._timing = None
        self._renderer.hide()

    def reset(self) -> dict[str, Any]:
        with self._lock:
            self._set_hidden_locked()
            return self.get_state()

    def close(self) -> None:
        with self._lock:
            self._set_hidden_locked()
            self._renderer.close()

    def get_state(self) -> dict[str, Any]:
        with self._lock:
            return {
                "state": self._display_state.state,
                "current_text": self._display_state.current_text,
                "current_event_id": self._display_state.current_event_id,
                "display_started_at": self._display_state.display_started_at,
                "fade_started_at": self._display_state.fade_started_at,
                "hold_until": self._display_state.hold_until,
                "fade_until": self._display_state.fade_until,
                "anchor_position": self._display_state.anchor_position,
                "opacity": self._display_state.opacity,
            }


class OverlayPresenter:
    """Thread-safe event publisher driving overlay lifecycle without blocking audio callbacks."""

    def __init__(
        self,
        overlay: OverlayBubble | None = None,
        overlay_factory: Callable[[], OverlayBubble] | None = None,
        tick_interval_seconds: float = 0.016,
        logger: Callable[[str], None] | None = None,
    ):
        self._overlay = overlay
        self._overlay_factory = overlay_factory
        self._tick_interval = max(0.005, float(tick_interval_seconds))
        self._logger = logger
        self._queue: "queue.SimpleQueue[tuple[str, str, float | None, int | None]]" = queue.SimpleQueue()
        self._thread: threading.Thread | None = None
        self._stop_event = threading.Event()
        self._seq_lock = threading.Lock()
        self._next_sequence = 1

    @classmethod
    def create_default(cls, logger: Callable[[str], None] | None = None) -> "OverlayPresenter":
        def _factory() -> OverlayBubble:
            try:
                renderer: OverlayRenderer = TkOverlayRenderer()
                if logger:
                    logger("[overlay] using Tk overlay renderer")
            except Exception as exc:
                renderer = NullOverlayRenderer()
                if logger:
                    logger(f"[overlay] failed to initialize Tk renderer: {exc}; using null renderer")
            return OverlayBubble(renderer=renderer)

        return cls(overlay=None, overlay_factory=_factory, logger=logger)

    def _log(self, message: str) -> None:
        if self._logger:
            self._logger(message)

    def _allocate_sequence(self) -> int:
        with self._seq_lock:
            seq = self._next_sequence
            self._next_sequence += 1
            return seq

    def publish_word(self, word: str, occurred_at: float | None = None, sequence: int | None = None) -> None:
        clean = word.strip()
        if not clean:
            return
        self._queue.put(("word", clean, occurred_at, sequence))

    def publish_hum(self, occurred_at: float | None = None, sequence: int | None = None) -> None:
        self._queue.put(("hum", "hum", occurred_at, sequence))

    def start(self) -> None:
        if self._thread and self._thread.is_alive():
            return
        self._stop_event.clear()
        self._thread = threading.Thread(target=self._run_loop, daemon=True)
        self._thread.start()

    def _run_loop(self) -> None:
        if self._overlay is None:
            if self._overlay_factory is not None:
                self._overlay = self._overlay_factory()
            else:
                self._overlay = OverlayBubble(renderer=NullOverlayRenderer())
        self._log("[overlay] presenter loop started")
        while not self._stop_event.is_set():
            drained = 0
            while True:
                try:
                    event_type, text, occurred_at, sequence = self._queue.get_nowait()
                except queue.Empty:
                    break
                seq = int(sequence) if sequence is not None else self._allocate_sequence()
                result = self._overlay.publish_event(event_type, text, occurred_at=occurred_at, sequence=seq)
                if result.get("accepted"):
                    self._log(f"[overlay] event accepted id={result.get('event_id')} text={text!r}")
                drained += 1
            self._overlay.tick()
            if drained == 0:
                time.sleep(self._tick_interval)
        self._overlay.close()
        self._log("[overlay] presenter loop stopped")

    def stop(self) -> None:
        self._stop_event.set()
        if self._thread is not None:
            self._thread.join(timeout=1.0)

    def reset(self) -> dict[str, Any]:
        if self._overlay is None:
            return {
                "state": "hidden",
                "current_text": None,
                "current_event_id": None,
                "display_started_at": None,
                "fade_started_at": None,
                "hold_until": None,
                "fade_until": None,
                "anchor_position": "bottom_left",
                "opacity": 0.0,
            }
        return self._overlay.reset()

    def get_state(self) -> dict[str, Any]:
        if self._overlay is None:
            return {
                "state": "hidden",
                "current_text": None,
                "current_event_id": None,
                "display_started_at": None,
                "fade_started_at": None,
                "hold_until": None,
                "fade_until": None,
                "anchor_position": "bottom_left",
                "opacity": 0.0,
            }
        return self._overlay.get_state()
