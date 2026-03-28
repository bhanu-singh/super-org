"""Structured logging with mandatory correlation fields."""

from __future__ import annotations

import logging
from typing import Any

REQUIRED = ("run_id", "company_id", "agent_id", "job_id")


def correlation_extra(
    *,
    run_id: str,
    company_id: str,
    agent_id: str,
    job_id: str,
    **more: str,
) -> dict[str, Any]:
    ctx: dict[str, Any] = {
        "run_id": run_id,
        "company_id": company_id,
        "agent_id": agent_id,
        "job_id": job_id,
        "service": "memory_broker",
        **more,
    }
    for key in REQUIRED:
        v = ctx.get(key)
        if v is None or (isinstance(v, str) and not v.strip()):
            raise ValueError(f"missing or empty correlation field: {key}")
    return ctx


def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)
