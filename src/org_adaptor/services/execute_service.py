"""Synchronous execute orchestration (US1 — policy stub, Hermes runner)."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any, Literal, cast
from uuid import UUID, uuid4

from shared.task_packet import TaskPacket

from org_adaptor.api.errors import HttpError
from org_adaptor.api.execute_models import ExecuteBody
from org_adaptor.persistence.job_store import TERMINAL_STATES, JobStore
from org_adaptor.services.hermes_runner import HermesRunnerPort, merge_process_env
from org_adaptor.services.usage_parser import UsageParseError, parse_hermes_stdout


def _task_goal(body: ExecuteBody) -> str:
    parts = [body.task_title.strip(), body.task_body.strip()]
    joined = "\n\n".join(p for p in parts if p)
    return joined if joined else "(no task text)"


def render_hermes_prompt(body: ExecuteBody) -> str:
    t = body.hermes.prompt_template.strip()
    if not t:
        return body.task_body
    try:
        return t.format(
            task_body=body.task_body,
            task_title=body.task_title,
            agent_name=body.agent_name,
            run_id=str(body.run_id),
        )
    except (KeyError, ValueError) as e:
        raise HttpError(
            400,
            "invalid_prompt_template",
            f"Invalid prompt_template: {e}",
        ) from e


def build_execute_response(
    job_id: UUID,
    *,
    exit_code: int | None,
    timed_out: bool,
    summary: str,
    session_id: str,
    usage: dict[str, int],
    cost_usd: float | None,
    result_json: dict[str, Any] | None = None,
) -> dict[str, Any]:
    return {
        "job_id": str(job_id),
        "exit_code": exit_code,
        "timed_out": timed_out,
        "summary": summary,
        "session_id": session_id,
        "usage": usage,
        "cost_usd": cost_usd,
        "result_json": result_json if result_json is not None else {},
        "log_ref": None,
        "degraded": None,
    }


def _terminal_state(*, timed_out: bool, exit_code: int | None) -> str:
    if timed_out:
        return "failed"
    if exit_code is None:
        return "failed"
    if exit_code != 0:
        return "failed"
    return "completed"


def _zero_usage() -> dict[str, int]:
    return {"input_tokens": 0, "output_tokens": 0, "total_tokens": 0}


async def run_sync_execute(
    *,
    body: ExecuteBody,
    idempotency_key: str,
    job_store: JobStore,
    runner: HermesRunnerPort,
) -> dict[str, Any]:
    cached = await job_store.fetch_terminal_by_idempotency(body.company_id, idempotency_key)
    if cached and cached.result_json is not None:
        return dict(cached.result_json)

    inflight = await job_store.fetch_nonterminal_by_idempotency(body.company_id, idempotency_key)
    if inflight is not None:
        raise HttpError(
            409,
            "idempotency_conflict",
            "Idempotency-Key is already associated with an in-flight job",
        )

    job_id = uuid4()
    task_packet = TaskPacket(
        job_id=job_id,
        company_id=body.company_id,
        agent_id=body.agent_id,
        employee_role="default",
        employee_instance_id=body.agent_id,
        task_goal=_task_goal(body),
        time_limit_sec=body.limits.timeout_sec,
        approval_mode="auto",
        max_iterations=body.limits.max_iterations,
        private_memory_refs=[],
        team_memory_refs=[],
        company_memory_refs=[],
        workspace_path=body.workspace.cwd,
        requested_outputs=["summary"],
        hermes_model=body.hermes.model,
        hermes_toolsets=body.hermes.enabled_toolsets,
        hermes_context_files=body.hermes.context_files,
        hermes_prompt_template=body.hermes.prompt_template,
        hermes_extra_args=body.hermes.extra_args,
        paperclip_env=body.paperclip_env,
        task_id=body.task_id,
    )
    packet_dict = task_packet.to_json_dict()

    inserted = await job_store.insert_job(
        job_id=job_id,
        company_id=body.company_id,
        agent_id=body.agent_id,
        run_id=body.run_id,
        task_id=body.task_id,
        state="running",
        idempotency_key=idempotency_key,
        task_packet_json=packet_dict,
        workspace_path=body.workspace.cwd,
        timeout_sec=body.limits.timeout_sec,
        grace_sec=body.limits.grace_sec,
    )
    if not inserted:
        existing = await job_store.fetch_by_idempotency(body.company_id, idempotency_key)
        if existing and existing.state in TERMINAL_STATES:
            if existing.result_json is not None:
                return dict(existing.result_json)
            raise HttpError(
                500,
                "inconsistent_job_state",
                "Terminal job row is missing result_json",
            )
        raise HttpError(
            409,
            "idempotency_conflict",
            "Idempotency-Key is already associated with an in-flight job",
        )

    started = datetime.now(UTC)
    await job_store.update_job(job_id, started_at=started)

    argv = [body.hermes.command, "chat", "-q", *body.hermes.extra_args]
    env = merge_process_env(
        workspace_env=body.workspace.env,
        paperclip_env=body.paperclip_env,
    )
    prompt = render_hermes_prompt(body)

    result = await runner.run(
        job_id=job_id,
        argv=argv,
        cwd=body.workspace.cwd,
        env=env,
        stdin_text=prompt,
        timeout_sec=body.limits.timeout_sec,
        grace_sec=body.limits.grace_sec,
    )

    finished = datetime.now(UTC)

    if result.timed_out:
        response = build_execute_response(
            job_id,
            exit_code=None,
            timed_out=True,
            summary="",
            session_id="",
            usage=_zero_usage(),
            cost_usd=None,
            result_json={"reason": "timeout"},
        )
        await job_store.update_job(
            job_id,
            state="failed",
            result_json=response,
            finished_at=finished,
        )
        return response

    try:
        parsed = parse_hermes_stdout(result.stdout)
    except UsageParseError as e:
        failed_response = build_execute_response(
            job_id,
            exit_code=result.exit_code,
            timed_out=False,
            summary=result.stderr.strip() or "hermes_output_invalid",
            session_id="",
            usage=_zero_usage(),
            cost_usd=None,
            result_json={"error": "hermes_output_invalid", "detail": str(e)},
        )
        await job_store.update_job(
            job_id,
            state="failed",
            result_json=failed_response,
            finished_at=finished,
        )
        raise HttpError(502, "hermes_output_invalid", str(e)) from e

    summary = parsed.summary_text.strip() or result.stderr.strip()
    response = build_execute_response(
        job_id,
        exit_code=result.exit_code,
        timed_out=False,
        summary=summary,
        session_id=parsed.session_id,
        usage=parsed.usage,
        cost_usd=parsed.cost_usd,
        result_json={"hermes_exit_code": result.exit_code},
    )
    state: Literal["completed", "failed"] = cast(
        Literal["completed", "failed"],
        _terminal_state(timed_out=False, exit_code=result.exit_code),
    )
    await job_store.update_job(
        job_id,
        state=state,
        result_json=response,
        finished_at=finished,
    )
    return response
