"""Minimal valid /v1/execute JSON + headers for US1 integration tests."""

from __future__ import annotations

from pathlib import Path
from uuid import uuid4


def correlation_headers(*, run_id: str, agent_id: str, company_id: str) -> dict[str, str]:
    return {
        "Idempotency-Key": run_id,
        "X-Paperclip-Run-Id": run_id,
        "X-Paperclip-Agent-Id": agent_id,
        "X-Paperclip-Company-Id": company_id,
    }


def execute_body(
    *,
    run_id: str,
    company_id: str,
    agent_id: str,
    prompt_template: str = "{task_body}",
    cwd: str | None = None,
) -> dict:
    return {
        "run_id": run_id,
        "company_id": company_id,
        "agent_id": agent_id,
        "agent_name": "Agent",
        "task_id": str(uuid4()),
        "task_title": "Title",
        "task_body": "Do the thing",
        "wake_reason": "issue_assigned",
        "workspace": {"cwd": cwd or str(Path.cwd()), "env": {"W": "1"}},
        "limits": {"timeout_sec": 120, "grace_sec": 5, "max_iterations": 5},
        "hermes": {
            "command": "hermes",
            "model": "m",
            "persist_session": True,
            "skip_memory": False,
            "enabled_toolsets": [],
            "context_files": [],
            "extra_args": [],
            "prompt_template": prompt_template,
        },
        "paperclip_env": {"P": "2"},
    }
