"""Validate TaskPacket JSON against the feature contract schema."""

from __future__ import annotations

import json
from pathlib import Path
from uuid import uuid4

import pytest
from jsonschema import Draft202012Validator
from jsonschema.validators import validator_for
from shared.task_packet import TaskPacket

REPO_ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = REPO_ROOT / "specs/001-platform-integration-spec/contracts/task-packet.schema.json"


@pytest.fixture
def task_packet_schema() -> dict:
    with SCHEMA_PATH.open(encoding="utf-8") as f:
        return json.load(f)


def _validator(schema: dict) -> Draft202012Validator:
    cls = validator_for(schema)
    cls.check_schema(schema)
    return cls(schema)  # type: ignore[return-value]


def test_task_packet_instance_validates_against_schema(task_packet_schema: dict) -> None:
    v = _validator(task_packet_schema)
    packet = TaskPacket(
        job_id=uuid4(),
        company_id=uuid4(),
        agent_id=uuid4(),
        employee_role="engineer",
        employee_instance_id=uuid4(),
        task_goal="Ship feature",
        time_limit_sec=300,
        approval_mode="auto",
        max_iterations=50,
        private_memory_refs=[],
        team_memory_refs=[],
        company_memory_refs=[],
        workspace_path="/tmp/ws",
        requested_outputs=["summary", "status"],
        hermes_model="anthropic/claude-sonnet-4",
        hermes_toolsets=["terminal", "file"],
        hermes_context_files=[],
        hermes_prompt_template="Do the task: {{task_body}}",
        hermes_extra_args=[],
        paperclip_env={"PAPERCLIP_API_URL": "https://example.com"},
        task_id=uuid4(),
    )
    instance = packet.to_json_dict()
    v.validate(instance)


def test_task_packet_roundtrip_json_dict(task_packet_schema: dict) -> None:
    v = _validator(task_packet_schema)
    packet = TaskPacket(
        job_id=uuid4(),
        company_id=uuid4(),
        agent_id=uuid4(),
        employee_role="researcher",
        employee_instance_id=uuid4(),
        task_goal="Research",
        time_limit_sec=120,
        approval_mode="hard",
        max_iterations=20,
        private_memory_refs=[uuid4()],
        team_memory_refs=[],
        company_memory_refs=[],
        workspace_path="/var/ws",
        requested_outputs=["candidate_skills"],
        hermes_model="m",
        hermes_toolsets=[],
        hermes_context_files=["/ctx/a.md"],
        hermes_prompt_template="x",
        hermes_extra_args=["--foo"],
        paperclip_env={},
        task_id=None,
    )
    d = packet.to_json_dict()
    v.validate(d)
    restored = TaskPacket.from_json_dict(d)
    assert restored.to_json_dict() == d
