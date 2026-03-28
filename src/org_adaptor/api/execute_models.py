"""Pydantic models for POST /v1/execute (contract org-adaptor-execute.md)."""

from __future__ import annotations

from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field


class WorkspaceModel(BaseModel):
    model_config = ConfigDict(extra="forbid")

    cwd: str = Field(min_length=1)
    env: dict[str, str] = Field(default_factory=dict)


class LimitsModel(BaseModel):
    model_config = ConfigDict(extra="forbid")

    timeout_sec: int = Field(ge=1)
    grace_sec: int = Field(ge=0)
    max_iterations: int = Field(ge=1)


class HermesModel(BaseModel):
    model_config = ConfigDict(extra="forbid")

    command: str = Field(default="hermes", min_length=1)
    model: str
    persist_session: bool
    skip_memory: bool
    enabled_toolsets: list[str] = Field(default_factory=list)
    context_files: list[str] = Field(default_factory=list)
    extra_args: list[str] = Field(default_factory=list)
    prompt_template: str


class ExecuteBody(BaseModel):
    model_config = ConfigDict(extra="forbid")

    run_id: UUID
    company_id: UUID
    agent_id: UUID
    agent_name: str
    task_id: UUID | None = None
    task_title: str
    task_body: str
    wake_reason: str
    workspace: WorkspaceModel
    limits: LimitsModel
    hermes: HermesModel
    paperclip_env: dict[str, str] = Field(default_factory=dict)


class ExecuteAsyncAccepted(BaseModel):
    job_id: str
    status: str = "queued"
