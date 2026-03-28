"""Event publisher stub (Phase 2)."""

from __future__ import annotations

import pytest
from shared.event_publisher import StubEventPublisher


@pytest.mark.asyncio
async def test_stub_publisher_noop() -> None:
    pub = StubEventPublisher()
    await pub.publish("hermes.job.completed", {"event_id": "x"})
