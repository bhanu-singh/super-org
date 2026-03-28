"""Shared correlation header validation for /v1/execute* routes."""

from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import Header

from org_adaptor.api.errors import HttpError
from org_adaptor.api.execute_models import ExecuteBody


def require_correlation_headers(
    idempotency_key: Annotated[str, Header(alias="Idempotency-Key")],
    x_run_id: Annotated[UUID, Header(alias="X-Paperclip-Run-Id")],
    x_agent_id: Annotated[UUID, Header(alias="X-Paperclip-Agent-Id")],
    x_company_id: Annotated[UUID, Header(alias="X-Paperclip-Company-Id")],
) -> tuple[str, UUID, UUID, UUID]:
    if not idempotency_key.strip():
        raise HttpError(400, "invalid_idempotency", "Idempotency-Key is required")
    return idempotency_key.strip(), x_run_id, x_agent_id, x_company_id


def match_body_to_headers(
    body: ExecuteBody,
    x_run_id: UUID,
    x_agent_id: UUID,
    x_company_id: UUID,
) -> None:
    if body.run_id != x_run_id:
        raise HttpError(
            400,
            "invalid_correlation",
            "X-Paperclip-Run-Id must match body.run_id",
        )
    if body.agent_id != x_agent_id:
        raise HttpError(
            400,
            "invalid_correlation",
            "X-Paperclip-Agent-Id must match body.agent_id",
        )
    if body.company_id != x_company_id:
        raise HttpError(
            400,
            "invalid_correlation",
            "X-Paperclip-Company-Id must match body.company_id",
        )
