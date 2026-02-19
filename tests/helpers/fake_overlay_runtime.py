from __future__ import annotations

from dataclasses import dataclass


@dataclass
class FakeClock:
    current: float = 0.0

    def now(self) -> float:
        return self.current

    def advance(self, seconds: float) -> float:
        self.current += seconds
        return self.current


@dataclass
class FakeOverlayRenderEvent:
    kind: str
    text: str | None = None
    opacity: float | None = None


class FakeOverlayRenderer:
    def __init__(self) -> None:
        self.events: list[FakeOverlayRenderEvent] = []

    def show(self, text: str, opacity: float) -> None:
        self.events.append(FakeOverlayRenderEvent(kind="show", text=text, opacity=opacity))

    def hide(self) -> None:
        self.events.append(FakeOverlayRenderEvent(kind="hide"))

    def close(self) -> None:
        self.events.append(FakeOverlayRenderEvent(kind="close"))

    def pump(self) -> None:
        self.events.append(FakeOverlayRenderEvent(kind="pump"))
