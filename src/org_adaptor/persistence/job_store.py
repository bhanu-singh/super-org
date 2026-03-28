"""Job store: PostgreSQL (asyncpg) or SQLite (aiosqlite)."""

from __future__ import annotations

import json
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Any, Literal
from uuid import UUID

import aiosqlite
import asyncpg

TERMINAL_STATES = frozenset({"completed", "failed", "cancelled"})
JobState = Literal["queued", "running", "completed", "failed", "cancelled"]


def _utc_now() -> datetime:
    return datetime.now(UTC)


def _sqlite_db_path(database_url: str) -> str:
    for prefix in ("sqlite+aiosqlite:///", "sqlite:///"):
        if database_url.startswith(prefix):
            return database_url[len(prefix) :]
    raise ValueError(f"unsupported SQLite URL: {database_url}")


SQLITE_DDLS = [
    """
    CREATE TABLE IF NOT EXISTS jobs (
        job_id TEXT PRIMARY KEY,
        company_id TEXT NOT NULL,
        agent_id TEXT NOT NULL,
        run_id TEXT NOT NULL,
        task_id TEXT,
        state TEXT NOT NULL,
        idempotency_key TEXT NOT NULL,
        task_packet_json TEXT,
        result_json TEXT,
        workspace_path TEXT,
        started_at TEXT,
        finished_at TEXT,
        timeout_sec INTEGER,
        grace_sec INTEGER,
        created_at TEXT NOT NULL DEFAULT (datetime('now')),
        updated_at TEXT NOT NULL DEFAULT (datetime('now')),
        UNIQUE (company_id, idempotency_key)
    )
    """,
    "CREATE INDEX IF NOT EXISTS idx_jobs_company_run ON jobs (company_id, run_id)",
    "CREATE INDEX IF NOT EXISTS idx_jobs_company_state ON jobs (company_id, state)",
]

POSTGRES_DDLS = [
    """
    CREATE TABLE IF NOT EXISTS jobs (
        job_id UUID PRIMARY KEY,
        company_id UUID NOT NULL,
        agent_id UUID NOT NULL,
        run_id UUID NOT NULL,
        task_id UUID,
        state TEXT NOT NULL,
        idempotency_key TEXT NOT NULL,
        task_packet_json JSONB,
        result_json JSONB,
        workspace_path TEXT,
        started_at TIMESTAMPTZ,
        finished_at TIMESTAMPTZ,
        timeout_sec INTEGER,
        grace_sec INTEGER,
        created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
        updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
        CONSTRAINT uq_jobs_company_idempotency UNIQUE (company_id, idempotency_key)
    )
    """,
    "CREATE INDEX IF NOT EXISTS idx_jobs_company_run ON jobs (company_id, run_id)",
    "CREATE INDEX IF NOT EXISTS idx_jobs_company_state ON jobs (company_id, state)",
]


@dataclass(frozen=True)
class JobRow:
    job_id: UUID
    company_id: UUID
    agent_id: UUID
    run_id: UUID
    task_id: UUID | None
    state: str
    idempotency_key: str
    task_packet_json: dict[str, Any] | None
    result_json: dict[str, Any] | None
    workspace_path: str | None
    started_at: datetime | None
    finished_at: datetime | None
    timeout_sec: int | None
    grace_sec: int | None


class JobStore:
    """Async job persistence."""

    def __init__(self, *, sqlite_conn: aiosqlite.Connection | None, pg_pool: asyncpg.Pool | None):
        self._sqlite = sqlite_conn
        self._pg = pg_pool

    @classmethod
    async def connect(cls, database_url: str) -> JobStore:
        if database_url.startswith("sqlite"):
            path = _sqlite_db_path(database_url)
            conn = await aiosqlite.connect(path)
            conn.row_factory = aiosqlite.Row
            return cls(sqlite_conn=conn, pg_pool=None)
        pool = await asyncpg.create_pool(database_url)
        return cls(sqlite_conn=None, pg_pool=pool)

    async def close(self) -> None:
        if self._sqlite:
            await self._sqlite.close()
        if self._pg:
            await self._pg.close()

    async def ensure_schema(self) -> None:
        if self._sqlite:
            for ddl in SQLITE_DDLS:
                await self._sqlite.execute(ddl)
            await self._sqlite.commit()
            return
        if self._pg:
            async with self._pg.acquire() as conn:
                for ddl in POSTGRES_DDLS:
                    await conn.execute(ddl)

    async def fetch_terminal_by_idempotency(
        self, company_id: UUID, idempotency_key: str
    ) -> JobRow | None:
        if self._sqlite:
            cur = await self._sqlite.execute(
                """
                SELECT * FROM jobs
                WHERE company_id = ? AND idempotency_key = ?
                  AND state IN ('completed', 'failed', 'cancelled')
                """,
                (str(company_id), idempotency_key),
            )
            row = await cur.fetchone()
            await cur.close()
            return _sqlite_row_to_job(row) if row else None
        if self._pg:
            row = await self._pg.fetchrow(
                """
                SELECT * FROM jobs
                WHERE company_id = $1::uuid AND idempotency_key = $2
                  AND state = ANY($3::text[])
                """,
                company_id,
                idempotency_key,
                list(TERMINAL_STATES),
            )
            return _pg_record_to_job(row) if row else None
        raise RuntimeError("job store not connected")

    async def fetch_by_idempotency(
        self, company_id: UUID, idempotency_key: str
    ) -> JobRow | None:
        if self._sqlite:
            cur = await self._sqlite.execute(
                "SELECT * FROM jobs WHERE company_id = ? AND idempotency_key = ?",
                (str(company_id), idempotency_key),
            )
            row = await cur.fetchone()
            await cur.close()
            return _sqlite_row_to_job(row) if row else None
        if self._pg:
            row = await self._pg.fetchrow(
                """
                SELECT * FROM jobs
                WHERE company_id = $1::uuid AND idempotency_key = $2
                """,
                company_id,
                idempotency_key,
            )
            return _pg_record_to_job(row) if row else None
        raise RuntimeError("job store not connected")

    async def fetch_nonterminal_by_idempotency(
        self, company_id: UUID, idempotency_key: str
    ) -> JobRow | None:
        if self._sqlite:
            cur = await self._sqlite.execute(
                """
                SELECT * FROM jobs
                WHERE company_id = ? AND idempotency_key = ?
                  AND state NOT IN ('completed', 'failed', 'cancelled')
                """,
                (str(company_id), idempotency_key),
            )
            row = await cur.fetchone()
            await cur.close()
            return _sqlite_row_to_job(row) if row else None
        if self._pg:
            row = await self._pg.fetchrow(
                """
                SELECT * FROM jobs
                WHERE company_id = $1::uuid AND idempotency_key = $2
                  AND state NOT IN ('completed', 'failed', 'cancelled')
                """,
                company_id,
                idempotency_key,
            )
            return _pg_record_to_job(row) if row else None
        raise RuntimeError("job store not connected")

    async def fetch_by_job_id(self, job_id: UUID) -> JobRow | None:
        if self._sqlite:
            cur = await self._sqlite.execute(
                "SELECT * FROM jobs WHERE job_id = ?",
                (str(job_id),),
            )
            row = await cur.fetchone()
            await cur.close()
            return _sqlite_row_to_job(row) if row else None
        if self._pg:
            row = await self._pg.fetchrow(
                "SELECT * FROM jobs WHERE job_id = $1::uuid",
                job_id,
            )
            return _pg_record_to_job(row) if row else None
        raise RuntimeError("job store not connected")

    async def insert_job(
        self,
        *,
        job_id: UUID,
        company_id: UUID,
        agent_id: UUID,
        run_id: UUID,
        task_id: UUID | None,
        state: JobState,
        idempotency_key: str,
        task_packet_json: dict[str, Any] | None,
        workspace_path: str | None,
        timeout_sec: int | None,
        grace_sec: int | None,
    ) -> bool:
        """Insert a new job row. Returns False if idempotency pair already exists."""
        now = _utc_now()
        if self._sqlite:
            try:
                await self._sqlite.execute(
                    """
                    INSERT INTO jobs (
                        job_id, company_id, agent_id, run_id, task_id, state,
                        idempotency_key, task_packet_json, result_json, workspace_path,
                        started_at, finished_at, timeout_sec, grace_sec, created_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, NULL, ?, NULL, NULL, ?, ?, ?, ?)
                    """,
                    (
                        str(job_id),
                        str(company_id),
                        str(agent_id),
                        str(run_id),
                        str(task_id) if task_id else None,
                        state,
                        idempotency_key,
                        json.dumps(task_packet_json) if task_packet_json else None,
                        workspace_path,
                        timeout_sec,
                        grace_sec,
                        now.isoformat(),
                        now.isoformat(),
                    ),
                )
                await self._sqlite.commit()
            except aiosqlite.IntegrityError:
                return False
            return True
        if self._pg:
            try:
                async with self._pg.acquire() as conn:
                    await conn.execute(
                        """
                        INSERT INTO jobs (
                            job_id, company_id, agent_id, run_id, task_id, state,
                            idempotency_key, task_packet_json, result_json, workspace_path,
                            started_at, finished_at, timeout_sec, grace_sec, created_at, updated_at
                        ) VALUES (
                            $1::uuid, $2::uuid, $3::uuid, $4::uuid, $5::uuid, $6,
                            $7, $8::jsonb, NULL, $9, NULL, NULL, $10, $11, $12, $13
                        )
                        """,
                        job_id,
                        company_id,
                        agent_id,
                        run_id,
                        task_id,
                        state,
                        idempotency_key,
                        task_packet_json,
                        workspace_path,
                        timeout_sec,
                        grace_sec,
                        now,
                        now,
                    )
            except asyncpg.UniqueViolationError:
                return False
            return True
        raise RuntimeError("job store not connected")

    async def update_job(
        self,
        job_id: UUID,
        *,
        state: JobState | None = None,
        task_packet_json: dict[str, Any] | None = None,
        result_json: dict[str, Any] | None = None,
        started_at: datetime | None = None,
        finished_at: datetime | None = None,
    ) -> None:
        now = _utc_now()
        if self._sqlite:
            sets: list[str] = ["updated_at = ?"]
            vals: list[Any] = [now.isoformat()]
            if state is not None:
                sets.append("state = ?")
                vals.append(state)
            if task_packet_json is not None:
                sets.append("task_packet_json = ?")
                vals.append(json.dumps(task_packet_json))
            if result_json is not None:
                sets.append("result_json = ?")
                vals.append(json.dumps(result_json))
            if started_at is not None:
                sets.append("started_at = ?")
                vals.append(started_at.isoformat())
            if finished_at is not None:
                sets.append("finished_at = ?")
                vals.append(finished_at.isoformat())
            vals.append(str(job_id))
            await self._sqlite.execute(
                f"UPDATE jobs SET {', '.join(sets)} WHERE job_id = ?",
                vals,
            )
            await self._sqlite.commit()
            return
        if self._pg:
            sets: list[str] = ["updated_at = $2"]
            args: list[Any] = [job_id, now]
            idx = 3
            if state is not None:
                sets.append(f"state = ${idx}")
                args.append(state)
                idx += 1
            if task_packet_json is not None:
                sets.append(f"task_packet_json = ${idx}::jsonb")
                args.append(task_packet_json)
                idx += 1
            if result_json is not None:
                sets.append(f"result_json = ${idx}::jsonb")
                args.append(result_json)
                idx += 1
            if started_at is not None:
                sets.append(f"started_at = ${idx}")
                args.append(started_at)
                idx += 1
            if finished_at is not None:
                sets.append(f"finished_at = ${idx}")
                args.append(finished_at)
                idx += 1
            sql = f"UPDATE jobs SET {', '.join(sets)} WHERE job_id = $1::uuid"
            async with self._pg.acquire() as conn:
                await conn.execute(sql, *args)
            return
        raise RuntimeError("job store not connected")


def _parse_dt_sqlite(v: str | None) -> datetime | None:
    if v is None:
        return None
    return datetime.fromisoformat(v.replace("Z", "+00:00"))


def _sqlite_row_to_job(row: aiosqlite.Row) -> JobRow:
    d = dict(row)
    tp = d.get("task_packet_json")
    rj = d.get("result_json")
    return JobRow(
        job_id=UUID(d["job_id"]),
        company_id=UUID(d["company_id"]),
        agent_id=UUID(d["agent_id"]),
        run_id=UUID(d["run_id"]),
        task_id=UUID(d["task_id"]) if d.get("task_id") else None,
        state=d["state"],
        idempotency_key=d["idempotency_key"],
        task_packet_json=json.loads(tp) if tp else None,
        result_json=json.loads(rj) if rj else None,
        workspace_path=d.get("workspace_path"),
        started_at=_parse_dt_sqlite(d.get("started_at")),
        finished_at=_parse_dt_sqlite(d.get("finished_at")),
        timeout_sec=d.get("timeout_sec"),
        grace_sec=d.get("grace_sec"),
    )


def _pg_record_to_job(row: asyncpg.Record) -> JobRow:
    d = dict(row)
    tp = d.get("task_packet_json")
    rj = d.get("result_json")
    return JobRow(
        job_id=d["job_id"],
        company_id=d["company_id"],
        agent_id=d["agent_id"],
        run_id=d["run_id"],
        task_id=d.get("task_id"),
        state=d["state"],
        idempotency_key=d["idempotency_key"],
        task_packet_json=dict(tp) if isinstance(tp, dict) else (json.loads(tp) if tp else None),
        result_json=dict(rj) if isinstance(rj, dict) else (json.loads(rj) if rj else None),
        workspace_path=d.get("workspace_path"),
        started_at=d.get("started_at"),
        finished_at=d.get("finished_at"),
        timeout_sec=d.get("timeout_sec"),
        grace_sec=d.get("grace_sec"),
    )

