"""render_hermes_prompt validation (str.format edge cases)."""

from __future__ import annotations

from uuid import uuid4

import pytest

from org_adaptor.api.errors import HttpError
from org_adaptor.api.execute_models import ExecuteBody, HermesModel, LimitsModel, WorkspaceModel
from org_adaptor.services.execute_service import render_hermes_prompt


def _body(*, prompt_template: str, task_body: str = "tb") -> ExecuteBody:
    rid = uuid4()
    return ExecuteBody(
        run_id=rid,
        company_id=uuid4(),
        agent_id=uuid4(),
        agent_name="n",
        task_id=None,
        task_title="",
        task_body=task_body,
        wake_reason="w",
        workspace=WorkspaceModel(cwd="/tmp", env={}),
        limits=LimitsModel(timeout_sec=1, grace_sec=0, max_iterations=1),
        hermes=HermesModel(
            command="h",
            model="m",
            persist_session=False,
            skip_memory=False,
            enabled_toolsets=[],
            context_files=[],
            extra_args=[],
            prompt_template=prompt_template,
        ),
        paperclip_env={},
    )


def test_empty_template_uses_task_body() -> None:
    b = _body(prompt_template="   ")
    assert render_hermes_prompt(b) == "tb"


def test_unknown_placeholder_keyerror() -> None:
    b = _body(prompt_template="{unknown}")
    with pytest.raises(HttpError) as ei:
        render_hermes_prompt(b)
    assert ei.value.code == "invalid_prompt_template"


def test_unclosed_brace_valueerror() -> None:
    b = _body(prompt_template="{task_body")
    with pytest.raises(HttpError) as ei:
        render_hermes_prompt(b)
    assert ei.value.code == "invalid_prompt_template"
