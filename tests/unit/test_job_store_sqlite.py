"""JobStore SQLite backend — schema, idempotency uniqueness, reads."""

from __future__ import annotations

from uuid import uuid4

import pytest

from org_adaptor.persistence.job_store import JobStore


@pytest.mark.asyncio
async def test_insert_same_idempotency_second_insert_fails(tmp_path) -> None:
    url = f"sqlite+aiosqlite:///{tmp_path}/j.sqlite"
    store = await JobStore.connect(url)
    await store.ensure_schema()
    cid = uuid4()
    key = "idem-1"
    j1, j2 = uuid4(), uuid4()
    ok1 = await store.insert_job(
        job_id=j1,
        company_id=cid,
        agent_id=uuid4(),
        run_id=uuid4(),
        task_id=None,
        state="running",
        idempotency_key=key,
        task_packet_json={"a": 1},
        workspace_path="/w",
        timeout_sec=1,
        grace_sec=1,
    )
    ok2 = await store.insert_job(
        job_id=j2,
        company_id=cid,
        agent_id=uuid4(),
        run_id=uuid4(),
        task_id=None,
        state="queued",
        idempotency_key=key,
        task_packet_json=None,
        workspace_path="/w",
        timeout_sec=1,
        grace_sec=1,
    )
    assert ok1 is True
    assert ok2 is False
    row = await store.fetch_by_idempotency(cid, key)
    assert row is not None
    assert row.job_id == j1
    await store.close()


@pytest.mark.asyncio
async def test_fetch_terminal_by_idempotency_filters_running(tmp_path) -> None:
    url = f"sqlite+aiosqlite:///{tmp_path}/j2.sqlite"
    store = await JobStore.connect(url)
    await store.ensure_schema()
    cid = uuid4()
    jid = uuid4()
    await store.insert_job(
        job_id=jid,
        company_id=cid,
        agent_id=uuid4(),
        run_id=uuid4(),
        task_id=None,
        state="running",
        idempotency_key="k",
        task_packet_json=None,
        workspace_path=None,
        timeout_sec=1,
        grace_sec=1,
    )
    assert await store.fetch_terminal_by_idempotency(cid, "k") is None
    await store.update_job(
        jid,
        state="completed",
        result_json={"job_id": str(jid), "summary": "x"},
    )
    term = await store.fetch_terminal_by_idempotency(cid, "k")
    assert term is not None
    assert term.result_json is not None
    assert term.result_json["summary"] == "x"
    await store.close()
