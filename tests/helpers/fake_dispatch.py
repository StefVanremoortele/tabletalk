from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class FakeDispatchRecorder:
    events: list[dict] = field(default_factory=list)

    def __call__(self, event: dict) -> None:
        self.events.append(event)