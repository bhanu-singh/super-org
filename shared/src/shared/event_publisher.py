"""Event bus publisher abstraction (Redis Streams in US7)."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any


class EventPublisher(ABC):
    @abstractmethod
    async def publish(self, event_type: str, envelope: dict[str, Any]) -> None:
        """Publish a platform event.

        Envelope must be JSON-serializable (e.g. PlatformEventEnvelope.to_json_dict()).
        """


class StubEventPublisher(EventPublisher):
    async def publish(self, event_type: str, envelope: dict[str, Any]) -> None:
        return None
