"""GET /v1/jobs/{job_id} and POST /v1/jobs/{job_id}/cancel."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends

from org_adaptor.api.errors import HttpError
from org_adaptor.deps import get_active_registry, get_job_store, verify_adaptor_auth
from org_adaptor.persistence.job_store import TERMINAL_STATES, JobRow, JobStore
from org_adaptor.services.active_jobs import ActiveJobRegistry

router = APIRouter(prefix="/jobs", tags=["jobs"])


def _zero_usage() -> dict[str, int]:
    return {"input_tokens": 0, "output_tokens": 0, "total_tokens": 0}


def job_to_public_dict(row: JobRow) -> dict:
    if row.state in TERMINAL_STATES and row.result_json is not None:
        out = dict(row.result_json)
        out["state"] = row.state
        return out
    return {"job_id": str(row.job_id), "state": row.state}


@router.get("/{job_id}", dependencies=[Depends(verify_adaptor_auth)])
async def get_job(
    job_id: UUID,
    store: Annotated[JobStore, Depends(get_job_store)],
) -> dict:
    row = await store.fetch_by_job_id(job_id)
    if row is None:
        raise HttpError(404, "job_not_found", str(job_id))
    return job_to_public_dict(row)


@router.post("/{job_id}/cancel", dependencies=[Depends(verify_adaptor_auth)])
async def cancel_job(
    job_id: UUID,
    store: Annotated[JobStore, Depends(get_job_store)],
    registry: Annotated[ActiveJobRegistry, Depends(get_active_registry)],
) -> dict:
    row = await store.fetch_by_job_id(job_id)
    if row is None:
        raise HttpError(404, "job_not_found", str(job_id))
    if row.state in TERMINAL_STATES:
        raise HttpError(400, "job_already_terminal", f"Job {job_id} is already terminal")

    if row.state == "running":
        await registry.cancel(job_id)

    finished = datetime.now(UTC)
    response = {
        "job_id": str(job_id),
        "exit_code": None,
        "timed_out": False,
        "summary": "cancelled",
        "session_id": "",
        "usage": _zero_usage(),
        "cost_usd": None,
        "result_json": {"reason": "cancelled"},
        "log_ref": None,
        "degraded": None,
        "state": "cancelled",
    }
    await store.update_job(
        job_id,
        state="cancelled",
        result_json=response,
        finished_at=finished,
    )
    return response
