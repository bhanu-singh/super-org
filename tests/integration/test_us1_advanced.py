"""US1 deeper scenarios: auth, validation, Hermes parse failure persistence, concurrency, jobs API."""

from __future__ import annotations

import asyncio
import json
from pathlib import Path
from uuid import UUID, uuid4

import httpx
import pytest
from asgi_lifespan import LifespanManager
from fastapi.testclient import TestClient

from org_adaptor.config import Settings
from org_adaptor.deps import get_hermes_runner
from org_adaptor.main import create_app
from org_adaptor.services.hermes_runner import HermesRunResult
from tests.integration.us1_payloads import correlation_headers, execute_body


def _telemetry_line() -> str:
    payload = {
        "session_id": "s1",
        "usage": {"input_tokens": 1, "output_tokens": 2, "total_tokens": 3},
        "cost_usd": None,
    }
    return "SUPER_ORG_TELEMETRY_JSON:" + json.dumps(payload)


class _BadStdoutRunner:
    def __init__(self) -> None:
        self.calls = 0

    async def run(
        self,
        *,
        job_id: UUID,
        argv: list[str],
        cwd: str,
        env: dict[str, str],
        stdin_text: str | None,
        timeout_sec: int,
        grace_sec: int,
    ) -> HermesRunResult:
        self.calls += 1
        return HermesRunResult(
            exit_code=0,
            stdout="missing telemetry entirely",
            stderr="",
            timed_out=False,
        )


class _SlowGoodRunner:
    def __init__(self) -> None:
        self.calls = 0

    async def run(
        self,
        *,
        job_id: UUID,
        argv: list[str],
        cwd: str,
        env: dict[str, str],
        stdin_text: str | None,
        timeout_sec: int,
        grace_sec: int,
    ) -> HermesRunResult:
        self.calls += 1
        await asyncio.sleep(0.2)
        return HermesRunResult(
            exit_code=0,
            stdout=f"ok\n{_telemetry_line()}",
            stderr="",
            timed_out=False,
        )


@pytest.mark.asyncio
async def test_concurrent_posts_same_idempotency_one_runner_call(
    test_settings: Settings,
) -> None:
    runner = _SlowGoodRunner()
    app = create_app(settings=test_settings)
    app.dependency_overrides[get_hermes_runner] = lambda: runner

    run_id = str(uuid4())
    company_id = str(uuid4())
    agent_id = str(uuid4())
    hdrs = correlation_headers(run_id=run_id, agent_id=agent_id, company_id=company_id)
    body = execute_body(run_id=run_id, company_id=company_id, agent_id=agent_id)

    async with LifespanManager(app):
        transport = httpx.ASGITransport(app=app)
        async with httpx.AsyncClient(transport=transport, base_url="http://test") as ac:
            async def hit() -> httpx.Response:
                return await ac.post("/v1/execute", json=body, headers=hdrs)

            r1, r2 = await asyncio.gather(hit(), hit())

    codes = {r1.status_code, r2.status_code}
    assert codes <= {200, 409}
    assert 200 in codes
    assert 409 in codes
    assert runner.calls == 1


def test_invalid_hermes_stdout_returns_502_then_idempotent_replay_200(
    test_settings: Settings,
) -> None:
    runner = _BadStdoutRunner()
    app = create_app(settings=test_settings)
    app.dependency_overrides[get_hermes_runner] = lambda: runner

    run_id = str(uuid4())
    company_id = str(uuid4())
    agent_id = str(uuid4())
    hdrs = correlation_headers(run_id=run_id, agent_id=agent_id, company_id=company_id)
    body = execute_body(run_id=run_id, company_id=company_id, agent_id=agent_id)

    with TestClient(app) as client:
        r1 = client.post("/v1/execute", json=body, headers=hdrs)
        assert r1.status_code == 502
        err = r1.json()["error"]
        assert err["code"] == "hermes_output_invalid"

        r2 = client.post("/v1/execute", json=body, headers=hdrs)
        assert r2.status_code == 200
        data = r2.json()
        assert data["result_json"].get("error") == "hermes_output_invalid"
        assert data["job_id"]

    assert runner.calls == 1


def test_adaptor_api_key_enforced(test_settings: Settings) -> None:
    secured = test_settings.model_copy(update={"adaptor_api_key": "correct-key"})
    app = create_app(settings=secured)
    runner = _BadStdoutRunner()
    app.dependency_overrides[get_hermes_runner] = lambda: runner

    run_id = str(uuid4())
    company_id = str(uuid4())
    agent_id = str(uuid4())
    hdrs = correlation_headers(run_id=run_id, agent_id=agent_id, company_id=company_id)
    body = execute_body(run_id=run_id, company_id=company_id, agent_id=agent_id)

    with TestClient(app) as client:
        r = client.post("/v1/execute", json=body, headers=hdrs)
        assert r.status_code == 401

        r2 = client.post(
            "/v1/execute",
            json=body,
            headers={**hdrs, "Authorization": "Bearer wrong"},
        )
        assert r2.status_code == 401

        r3 = client.post(
            "/v1/execute",
            json=body,
            headers={**hdrs, "Authorization": "Bearer correct-key"},
        )
        assert r3.status_code == 502


def test_correlation_header_mismatch_run_id(test_settings: Settings) -> None:
    app = create_app(settings=test_settings)
    runner = _BadStdoutRunner()
    app.dependency_overrides[get_hermes_runner] = lambda: runner

    run_body = str(uuid4())
    company_id = str(uuid4())
    agent_id = str(uuid4())
    hdrs = correlation_headers(
        run_id=str(uuid4()),
        agent_id=agent_id,
        company_id=company_id,
    )
    body = execute_body(run_id=run_body, company_id=company_id, agent_id=agent_id)

    with TestClient(app) as client:
        r = client.post("/v1/execute", json=body, headers=hdrs)
        assert r.status_code == 400
        assert r.json()["error"]["code"] == "invalid_correlation"


def test_get_job_404(test_settings: Settings) -> None:
    app = create_app(settings=test_settings)
    with TestClient(app) as client:
        r = client.get(f"/v1/jobs/{uuid4()}")
        assert r.status_code == 404


def test_execute_then_cancel_terminal_fails(test_settings: Settings) -> None:
    class _OkRunner:
        async def run(
            self,
            *,
            job_id: UUID,
            argv: list[str],
            cwd: str,
            env: dict[str, str],
            stdin_text: str | None,
            timeout_sec: int,
            grace_sec: int,
        ) -> HermesRunResult:
            return HermesRunResult(
                exit_code=0,
                stdout=f"done\n{_telemetry_line()}",
                stderr="",
                timed_out=False,
            )

    app = create_app(settings=test_settings)
    app.dependency_overrides[get_hermes_runner] = lambda: _OkRunner()

    run_id = str(uuid4())
    company_id = str(uuid4())
    agent_id = str(uuid4())
    hdrs = correlation_headers(run_id=run_id, agent_id=agent_id, company_id=company_id)
    body = execute_body(run_id=run_id, company_id=company_id, agent_id=agent_id)

    with TestClient(app) as client:
        ex = client.post("/v1/execute", json=body, headers=hdrs)
        assert ex.status_code == 200
        jid = ex.json()["job_id"]
        cancel = client.post(f"/v1/jobs/{jid}/cancel")
        assert cancel.status_code == 400
        assert cancel.json()["error"]["code"] == "job_already_terminal"


def test_execute_async_idempotency_conflict_with_prior_execute(
    test_settings: Settings,
) -> None:
    class _OkRunner:
        async def run(
            self,
            *,
            job_id: UUID,
            argv: list[str],
            cwd: str,
            env: dict[str, str],
            stdin_text: str | None,
            timeout_sec: int,
            grace_sec: int,
        ) -> HermesRunResult:
            return HermesRunResult(
                exit_code=0,
                stdout=f"x\n{_telemetry_line()}",
                stderr="",
                timed_out=False,
            )

    app = create_app(settings=test_settings)
    app.dependency_overrides[get_hermes_runner] = lambda: _OkRunner()

    run_id = str(uuid4())
    company_id = str(uuid4())
    agent_id = str(uuid4())
    hdrs = correlation_headers(run_id=run_id, agent_id=agent_id, company_id=company_id)
    body = execute_body(run_id=run_id, company_id=company_id, agent_id=agent_id)

    with TestClient(app) as client:
        assert client.post("/v1/execute", json=body, headers=hdrs).status_code == 200
        async_r = client.post("/v1/execute/async", json=body, headers=hdrs)
        assert async_r.status_code == 409
