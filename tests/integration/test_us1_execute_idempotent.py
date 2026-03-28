"""US1: duplicate Idempotency-Key returns cached terminal result (runner invoked once)."""

from __future__ import annotations

import json
from pathlib import Path
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient

from org_adaptor.deps import get_hermes_runner
from org_adaptor.main import create_app
from org_adaptor.services.hermes_runner import HermesRunResult


def _telemetry_line(session_id: str = "s1") -> str:
    payload = {
        "session_id": session_id,
        "usage": {"input_tokens": 1, "output_tokens": 2, "total_tokens": 3},
        "cost_usd": None,
    }
    return "SUPER_ORG_TELEMETRY_JSON:" + json.dumps(payload)


class _RecordingRunner:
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
            stdout=f"ok\n{_telemetry_line()}",
            stderr="",
            timed_out=False,
        )


@pytest.fixture
def recording_runner() -> _RecordingRunner:
    return _RecordingRunner()


@pytest.fixture
def client(test_settings: Settings, recording_runner: _RecordingRunner):
    app = create_app(settings=test_settings)
    app.dependency_overrides[get_hermes_runner] = lambda: recording_runner
    with TestClient(app) as c:
        yield c


def _headers(run_id: str, agent_id: str, company_id: str) -> dict[str, str]:
    return {
        "Idempotency-Key": run_id,
        "X-Paperclip-Run-Id": run_id,
        "X-Paperclip-Agent-Id": agent_id,
        "X-Paperclip-Company-Id": company_id,
    }


def _body(run_id: str, company_id: str, agent_id: str) -> dict:
    return {
        "run_id": run_id,
        "company_id": company_id,
        "agent_id": agent_id,
        "agent_name": "Agent",
        "task_id": str(uuid4()),
        "task_title": "Title",
        "task_body": "Do the thing",
        "wake_reason": "issue_assigned",
        "workspace": {"cwd": str(Path.cwd()), "env": {}},
        "limits": {"timeout_sec": 120, "grace_sec": 5, "max_iterations": 5},
        "hermes": {
            "command": "hermes",
            "model": "m",
            "persist_session": True,
            "skip_memory": False,
            "enabled_toolsets": [],
            "context_files": [],
            "extra_args": [],
            "prompt_template": "{task_body}",
        },
        "paperclip_env": {},
    }


def test_execute_idempotent_replays_without_second_runner_call(
    client: TestClient,
    recording_runner: _RecordingRunner,
) -> None:
    run_id = str(uuid4())
    company_id = str(uuid4())
    agent_id = str(uuid4())
    hdrs = _headers(run_id, agent_id, company_id)
    body = _body(run_id, company_id, agent_id)

    r1 = client.post("/v1/execute", json=body, headers=hdrs)
    assert r1.status_code == 200, r1.text
    r2 = client.post("/v1/execute", json=body, headers=hdrs)
    assert r2.status_code == 200, r2.text

    assert recording_runner.calls == 1
    assert r1.json()["job_id"] == r2.json()["job_id"]
    assert r1.json()["summary"] == r2.json()["summary"]
