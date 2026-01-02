from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional


@dataclass
class Event:
    """Single resolved event derived from an action."""

    index: int
    action_type: str
    payload: Dict[str, Any]
    seed: Optional[int] = None


class EventLog:
    """Deterministic list of events that can be replayed."""

    def __init__(self) -> None:
        self._events: List[Event] = []

    def append(self, event: Event) -> None:
        self._events.append(event)

    def __iter__(self):
        return iter(self._events)

    def __len__(self) -> int:  # pragma: no cover - trivial
        return len(self._events)

    def to_list(self) -> List[Dict]:
        return [event.__dict__ for event in self._events]

    @staticmethod
    def from_list(data: List[Dict]) -> "EventLog":
        log = EventLog()
        for index, event in enumerate(data):
            log.append(Event(index=index, action_type=event["action_type"], payload=event["payload"], seed=event.get("seed")))
        return log
