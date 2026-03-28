"""Canonical work packet — aligned with contracts/task-packet.schema.json."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from typing import Any, Literal
from uuid import UUID

ApprovalMode = Literal["auto", "soft", "hard"]
RequestedOutput = Literal[
    "summary",
    "artifact_links",
    "status",
    "cost_breakdown",
    "candidate_skills",
]


def _uuid_str(obj: Any) -> Any:
    if isinstance(obj, UUID):
        return str(obj)
    if isinstance(obj, dict):
        return {k: _uuid_str(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_uuid_str(v) for v in obj]
    return obj


@dataclass(frozen=True, slots=True)
class TaskPacket:
    job_id: UUID
    company_id: UUID
    agent_id: UUID
    employee_role: str
    employee_instance_id: UUID
    task_goal: str
    time_limit_sec: int
    approval_mode: ApprovalMode
    max_iterations: int
    private_memory_refs: list[UUID]
    team_memory_refs: list[UUID]
    company_memory_refs: list[UUID]
    workspace_path: str
    requested_outputs: list[RequestedOutput]
    hermes_model: str
    hermes_toolsets: list[str]
    hermes_context_files: list[str]
    hermes_prompt_template: str
    hermes_extra_args: list[str]
    paperclip_env: dict[str, str]
    task_id: UUID | None = None
    company_goal: str | None = None
    project_goal: str | None = None
    budget_limit_usd: float | None = None
    workspace_branch: str | None = None
    hermes_session_id: str | None = None

    def to_json_dict(self) -> dict[str, Any]:
        raw = asdict(self)
        return _uuid_str(raw)

    @classmethod
    def from_json_dict(cls, data: dict[str, Any]) -> TaskPacket:
        def u(key: str, required: bool = True) -> UUID | None:
            v = data.get(key)
            if v is None:
                if required:
                    raise ValueError(f"missing {key}")
                return None
            return UUID(str(v))

        def ulist(key: str) -> list[UUID]:
            return [UUID(str(x)) for x in data[key]]

        outs: list[RequestedOutput] = list(data["requested_outputs"])  # type: ignore[arg-type]
        return cls(
            job_id=u("job_id"),
            company_id=u("company_id"),
            agent_id=u("agent_id"),
            employee_role=str(data["employee_role"]),
            employee_instance_id=u("employee_instance_id"),
            task_goal=str(data["task_goal"]),
            time_limit_sec=int(data["time_limit_sec"]),
            approval_mode=data["approval_mode"],  # type: ignore[assignment]
            max_iterations=int(data["max_iterations"]),
            private_memory_refs=ulist("private_memory_refs"),
            team_memory_refs=ulist("team_memory_refs"),
            company_memory_refs=ulist("company_memory_refs"),
            workspace_path=str(data["workspace_path"]),
            requested_outputs=outs,
            hermes_model=str(data["hermes_model"]),
            hermes_toolsets=list(data["hermes_toolsets"]),
            hermes_context_files=list(data["hermes_context_files"]),
            hermes_prompt_template=str(data["hermes_prompt_template"]),
            hermes_extra_args=list(data["hermes_extra_args"]),
            paperclip_env=dict(data["paperclip_env"]),
            task_id=u("task_id", required=False),
            company_goal=data.get("company_goal"),
            project_goal=data.get("project_goal"),
            budget_limit_usd=data.get("budget_limit_usd"),
            workspace_branch=data.get("workspace_branch"),
            hermes_session_id=data.get("hermes_session_id"),
        )
