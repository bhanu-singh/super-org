"""Track in-flight Hermes subprocesses for cooperative cancel."""

from __future__ import annotations

import asyncio
from uuid import UUID


class ActiveJobRegistry:
    def __init__(self) -> None:
        self._jobs: dict[UUID, tuple[asyncio.subprocess.Process, int]] = {}

    def register(self, job_id: UUID, proc: asyncio.subprocess.Process, *, grace_sec: int) -> None:
        self._jobs[job_id] = (proc, grace_sec)

    def unregister(self, job_id: UUID) -> None:
        self._jobs.pop(job_id, None)

    async def cancel(self, job_id: UUID) -> bool:
        """Send SIGTERM, then SIGKILL after grace. Returns True if a process was cancelled."""
        entry = self._jobs.get(job_id)
        if entry is None:
            return False
        proc, grace_sec = entry
        if proc.returncode is not None:
            return False
        proc.terminate()
        try:
            await asyncio.wait_for(proc.wait(), timeout=max(grace_sec, 1))
        except TimeoutError:
            proc.kill()
            await proc.wait()
        return True
