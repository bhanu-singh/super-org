"""POST /v1/execute/async — queue stub (202)."""

from __future__ import annotations

from typing import Annotated
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends

from org_adaptor.api.errors import HttpError
from org_adaptor.api.execute_models import ExecuteAsyncAccepted, ExecuteBody
from org_adaptor.api.routes.execute_common import match_body_to_headers, require_correlation_headers
from org_adaptor.deps import get_job_store, verify_adaptor_auth
from org_adaptor.persistence.job_store import JobStore

router = APIRouter(tags=["execute"])


@router.post("/execute/async", dependencies=[Depends(verify_adaptor_auth)])
async def execute_async(
    body: ExecuteBody,
    hdr: Annotated[tuple[str, UUID, UUID, UUID], Depends(require_correlation_headers)],
    store: Annotated[JobStore, Depends(get_job_store)],
) -> ExecuteAsyncAccepted:
    match_body_to_headers(body, hdr[1], hdr[2], hdr[3])
    job_id = uuid4()
    ok = await store.insert_job(
        job_id=job_id,
        company_id=body.company_id,
        agent_id=body.agent_id,
        run_id=body.run_id,
        task_id=body.task_id,
        state="queued",
        idempotency_key=hdr[0],
        task_packet_json=None,
        workspace_path=body.workspace.cwd,
        timeout_sec=body.limits.timeout_sec,
        grace_sec=body.limits.grace_sec,
    )
    if not ok:
        raise HttpError(
            409,
            "idempotency_conflict",
            "Idempotency-Key already exists; async stub does not replay queued jobs",
        )
    return ExecuteAsyncAccepted(job_id=str(job_id))
