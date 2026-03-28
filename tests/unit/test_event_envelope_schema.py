"""Validate event envelope against the feature contract schema."""

from __future__ import annotations

import json
from pathlib import Path
from uuid import uuid4

import pytest
from jsonschema import Draft202012Validator
from jsonschema.validators import validator_for
from shared.events import HERMES_JOB_COMPLETED, PlatformEventEnvelope

REPO_ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = REPO_ROOT / "specs/001-platform-integration-spec/contracts/event-envelope.schema.json"


@pytest.fixture
def envelope_schema() -> dict:
    with SCHEMA_PATH.open(encoding="utf-8") as f:
        return json.load(f)


def _validator(schema: dict) -> Draft202012Validator:
    cls = validator_for(schema)
    cls.check_schema(schema)
    return cls(schema)  # type: ignore[return-value]


def test_envelope_validates(envelope_schema: dict) -> None:
    v = _validator(envelope_schema)
    env = PlatformEventEnvelope.create(
        event_type=HERMES_JOB_COMPLETED,
        company_id=uuid4(),
        correlation_id=str(uuid4()),
        payload={"job_id": str(uuid4())},
        agent_id=uuid4(),
    )
    instance = env.to_json_dict()
    v.validate(instance)


def test_envelope_without_agent_validates(envelope_schema: dict) -> None:
    v = _validator(envelope_schema)
    env = PlatformEventEnvelope.create(
        event_type="paperclip.task.assigned",
        company_id=uuid4(),
        correlation_id="run-1",
        payload={},
        agent_id=None,
    )
    v.validate(env.to_json_dict())
