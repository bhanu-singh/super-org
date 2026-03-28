"""POST /v1/execute — synchronous bounded run."""

from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends

from org_adaptor.api.execute_models import ExecuteBody
from org_adaptor.api.routes.execute_common import match_body_to_headers, require_correlation_headers
from org_adaptor.deps import get_hermes_runner, get_job_store, verify_adaptor_auth
from org_adaptor.persistence.job_store import JobStore
from org_adaptor.services.execute_service import run_sync_execute
from org_adaptor.services.hermes_runner import HermesRunnerPort

router = APIRouter(tags=["execute"])


@router.post("/execute", dependencies=[Depends(verify_adaptor_auth)])
async def execute(
    body: ExecuteBody,
    hdr: Annotated[tuple[str, UUID, UUID, UUID], Depends(require_correlation_headers)],
    store: Annotated[JobStore, Depends(get_job_store)],
    runner: Annotated[HermesRunnerPort, Depends(get_hermes_runner)],
) -> dict:
    match_body_to_headers(body, hdr[1], hdr[2], hdr[3])
    return await run_sync_execute(
        body=body,
        idempotency_key=hdr[0],
        job_store=store,
        runner=runner,
    )
