"""Shared fixtures for integration tests."""

from __future__ import annotations

from pathlib import Path

import pytest

from org_adaptor.config import Settings


@pytest.fixture
def test_settings(tmp_path: Path) -> Settings:
    db_path = tmp_path / "jobs.sqlite"
    return Settings(
        data_dir=tmp_path,
        database_url=f"sqlite+aiosqlite:///{db_path}",
        redis_url="redis://127.0.0.1:6379/0",
        event_bus_redis_url="redis://127.0.0.1:6379/1",
        memory_broker_url="http://127.0.0.1:8081",
        policy_engine_url="http://127.0.0.1:8082",
        eval_engine_url="http://127.0.0.1:8083",
    )
