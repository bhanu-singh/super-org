"""Hermes CLI subprocess runner (async)."""

from __future__ import annotations

import asyncio
import os
from dataclasses import dataclass
from typing import Protocol
from uuid import UUID

from org_adaptor.services.active_jobs import ActiveJobRegistry


@dataclass(frozen=True, slots=True)
class HermesRunResult:
    exit_code: int | None
    stdout: str
    stderr: str
    timed_out: bool


class HermesRunnerPort(Protocol):
    async def run(
        self,
        *,
        job_id: UUID,
        argv: list[str],
        cwd: str,
        env: dict[str, str],
        stdin_text: str | None,
        timeout_sec: int,
        grace_sec: int,
    ) -> HermesRunResult:
        """Spawn Hermes; register `job_id` until the process exits or times out."""
        ...


class HermesSubprocessRunner:
    """Runs `argv` with asyncio subprocess + timeout; supports cancel via `ActiveJobRegistry`."""

    def __init__(self, registry: ActiveJobRegistry) -> None:
        self._registry = registry

    async def run(
        self,
        *,
        job_id: UUID,
        argv: list[str],
        cwd: str,
        env: dict[str, str],
        stdin_text: str | None,
        timeout_sec: int,
        grace_sec: int,
    ) -> HermesRunResult:
        proc = await asyncio.create_subprocess_exec(
            *argv,
            cwd=cwd,
            env=env,
            stdin=asyncio.subprocess.PIPE if stdin_text else asyncio.subprocess.DEVNULL,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        self._registry.register(job_id, proc, grace_sec=grace_sec)
        stdin_bytes = stdin_text.encode("utf-8") if stdin_text else None
        try:
            stdout_b, stderr_b = await asyncio.wait_for(
                proc.communicate(input=stdin_bytes),
                timeout=timeout_sec,
            )
            code = proc.returncode
            return HermesRunResult(
                exit_code=code,
                stdout=stdout_b.decode("utf-8", errors="replace"),
                stderr=stderr_b.decode("utf-8", errors="replace"),
                timed_out=False,
            )
        except TimeoutError:
            proc.kill()
            await proc.wait()
            return HermesRunResult(
                exit_code=None,
                stdout="",
                stderr="",
                timed_out=True,
            )
        finally:
            self._registry.unregister(job_id)


def merge_process_env(
    *,
    workspace_env: dict[str, str],
    paperclip_env: dict[str, str],
) -> dict[str, str]:
    """Child environment: current process env, then workspace env, then Paperclip passthrough."""
    base = dict(os.environ)
    base.update(workspace_env)
    base.update(paperclip_env)
    return base
