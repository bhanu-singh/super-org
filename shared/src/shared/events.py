"""Platform event types and envelope — aligned with contracts/event-envelope.schema.json."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import UTC, datetime
from typing import Any
from uuid import UUID, uuid4

# Catalog: docs/system-architecture.md §11.1
PAPERCLIP_TASK_ASSIGNED = "paperclip.task.assigned"
PAPERCLIP_TASK_UPDATED = "paperclip.task.updated"
PAPERCLIP_APPROVAL_REQUIRED = "paperclip.approval.required"
PAPERCLIP_APPROVAL_RESOLVED = "paperclip.approval.resolved"
HERMES_JOB_QUEUED = "hermes.job.queued"
HERMES_JOB_STARTED = "hermes.job.started"
HERMES_JOB_COMPLETED = "hermes.job.completed"
HERMES_JOB_FAILED = "hermes.job.failed"
MEMORY_ITEM_COLLECTED = "memory.item.collected"
MEMORY_ITEM_CLASSIFIED = "memory.item.classified"
MEMORY_ITEM_INGESTED = "memory.item.ingested"
MEMORY_ITEM_REJECTED = "memory.item.rejected"
SKILL_CANDIDATE_CREATED = "skill.candidate.created"
SKILL_EVALUATED = "skill.evaluated"
SKILL_PROMOTED = "skill.promoted"
SKILL_DISTRIBUTED = "skill.distributed"
POLICY_VIOLATION_DETECTED = "policy.violation.detected"


def _iso(dt: datetime | None = None) -> str:
    return (dt or datetime.now(UTC)).isoformat().replace("+00:00", "Z")


@dataclass(frozen=True, slots=True)
class PlatformEventEnvelope:
    event_id: UUID
    event_type: str
    timestamp: str
    company_id: UUID
    correlation_id: str
    payload: dict[str, Any]
    agent_id: UUID | None = None

    def to_json_dict(self) -> dict[str, Any]:
        d = asdict(self)
        d["event_id"] = str(self.event_id)
        d["company_id"] = str(self.company_id)
        if self.agent_id is not None:
            d["agent_id"] = str(self.agent_id)
        else:
            d["agent_id"] = None
        return d

    @classmethod
    def create(
        cls,
        *,
        event_type: str,
        company_id: UUID,
        correlation_id: str,
        payload: dict[str, Any],
        agent_id: UUID | None = None,
        event_id: UUID | None = None,
        timestamp: str | None = None,
    ) -> PlatformEventEnvelope:
        return cls(
            event_id=event_id or uuid4(),
            event_type=event_type,
            timestamp=timestamp or _iso(),
            company_id=company_id,
            correlation_id=correlation_id,
            payload=payload,
            agent_id=agent_id,
        )
