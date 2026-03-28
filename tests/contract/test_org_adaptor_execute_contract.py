"""Contract checks vs specs/001-platform-integration-spec/contracts/org-adaptor-execute.md."""

from __future__ import annotations

from pathlib import Path
from uuid import uuid4

import pytest
from pydantic import BaseModel, ConfigDict, Field, ValidationError

REPO_ROOT = Path(__file__).resolve().parents[2]
CONTRACT = REPO_ROOT / "specs/001-platform-integration-spec/contracts/org-adaptor-execute.md"


def test_contract_file_exists() -> None:
    assert CONTRACT.is_file(), "org-adaptor-execute.md must exist for this feature"


# Minimal shapes mirroring the markdown contract (required fields only).


class _ContractWorkspace(BaseModel):
    model_config = ConfigDict(extra="forbid")

    cwd: str
    env: dict[str, str] = Field(default_factory=dict)


class _ContractLimits(BaseModel):
    model_config = ConfigDict(extra="forbid")

    timeout_sec: int
    grace_sec: int
    max_iterations: int


class _ContractHermes(BaseModel):
    model_config = ConfigDict(extra="forbid")

    command: str
    model: str
    persist_session: bool
    skip_memory: bool
    enabled_toolsets: list[str]
    context_files: list[str]
    extra_args: list[str]
    prompt_template: str


class _ContractExecuteRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    run_id: str
    company_id: str
    agent_id: str
    agent_name: str
    task_id: str | None
    task_title: str
    task_body: str
    wake_reason: str
    workspace: _ContractWorkspace
    limits: _ContractLimits
    hermes: _ContractHermes
    paperclip_env: dict[str, str]


class _ContractUsage(BaseModel):
    model_config = ConfigDict(extra="forbid")

    input_tokens: int
    output_tokens: int
    total_tokens: int


class _ContractExecuteResponse200(BaseModel):
    model_config = ConfigDict(extra="forbid")

    job_id: str
    exit_code: int | None
    timed_out: bool
    summary: str
    session_id: str
    usage: _ContractUsage
    cost_usd: float | None
    result_json: dict
    log_ref: str | None
    degraded: dict | None


class _ContractExecuteAsync202(BaseModel):
    model_config = ConfigDict(extra="forbid")

    job_id: str
    status: str


class _ContractErrorEnvelope(BaseModel):
    model_config = ConfigDict(extra="forbid")

    error: _ContractErrorBody


class _ContractErrorBody(BaseModel):
    model_config = ConfigDict(extra="forbid")

    code: str
    message: str
    detail: str | None = None


def _sample_request_payload() -> dict:
    rid = str(uuid4())
    cid = str(uuid4())
    aid = str(uuid4())
    tid = str(uuid4())
    return {
        "run_id": rid,
        "company_id": cid,
        "agent_id": aid,
        "agent_name": "Test Agent",
        "task_id": tid,
        "task_title": "t",
        "task_body": "body",
        "wake_reason": "issue_assigned",
        "workspace": {"cwd": "/tmp/ws", "env": {"FOO": "bar"}},
        "limits": {"timeout_sec": 60, "grace_sec": 5, "max_iterations": 10},
        "hermes": {
            "command": "hermes",
            "model": "test-model",
            "persist_session": True,
            "skip_memory": False,
            "enabled_toolsets": ["bash"],
            "context_files": ["/tmp/a.md"],
            "extra_args": [],
            "prompt_template": "{task_body}",
        },
        "paperclip_env": {"PAPERCLIP_API_URL": "http://example.invalid"},
    }


def _sample_response_200_payload() -> dict:
    jid = str(uuid4())
    return {
        "job_id": jid,
        "exit_code": 0,
        "timed_out": False,
        "summary": "done",
        "session_id": "sess-1",
        "usage": {"input_tokens": 1, "output_tokens": 2, "total_tokens": 3},
        "cost_usd": None,
        "result_json": {},
        "log_ref": None,
        "degraded": None,
    }


def test_execute_request_matches_contract_shape() -> None:
    body = _ContractExecuteRequest.model_validate(_sample_request_payload())
    assert body.run_id
    assert body.workspace.cwd == "/tmp/ws"


def test_execute_response_200_matches_contract_shape() -> None:
    _ContractExecuteResponse200.model_validate(_sample_response_200_payload())


def test_execute_async_202_matches_contract_shape() -> None:
    _ContractExecuteAsync202.model_validate({"job_id": str(uuid4()), "status": "queued"})


def test_error_envelope_matches_contract_shape() -> None:
    _ContractErrorEnvelope.model_validate(
        {"error": {"code": "policy_denied", "message": "no", "detail": "x"}}
    )


def test_error_envelope_rejects_unknown_keys() -> None:
    with pytest.raises(ValidationError):
        _ContractErrorEnvelope.model_validate(
            {"error": {"code": "x", "message": "m"}, "extra": 1}
        )
