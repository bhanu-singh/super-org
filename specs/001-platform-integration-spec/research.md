# Research: Super-Org AI Company Platform

**Feature**: `001-platform-integration-spec`  
**Date**: 2025-03-27  
**Sources**: `docs/system-architecture.md`, `docs/requirements.md`, `spec.md`

## R-1: Integration service language and framework

**Decision**: Implement the **execution bridge** at the **repository root**
(`src/org_adaptor/`) plus **memory-broker**, **policy-engine**, and **eval-engine** as
**Python 3.12+** services using **FastAPI** and **uvicorn**, with **pydantic-settings**
for configuration.

**Rationale**: Architecture document standardizes on FastAPI for the Paperclip-facing
gateway, aligns with Hermes (Python) for subprocess and optional in-process helpers,
and keeps one toolchain for four related HTTP services. Strong typing matches
contract-heavy boundaries (TaskPacket, events).

**Alternatives considered**:

- **Rust + Axum** (requirements §14.3): Stronger isolation and performance for the
  runner edge; rejected for MVP to reduce language split and speed delivery; may
  re-evaluate for hot path only later.
- **Node.js**: Smoother alignment with Paperclip’s stack; rejected to keep Hermes
  filesystem and SQLite integration in one ecosystem.

---

## R-2: Persistence and search

**Decision**: **PostgreSQL 17** with **pgvector** for memory broker primary store
(embeddings + relational metadata + FTS). **Redis 7** (Streams) for the event bus in
production; **in-memory** or single Redis for dev. Execution bridge **job store**:
**SQLite** for single-node / Compose MVP; **PostgreSQL** when running multiple
execution-bridge replicas.

**Rationale**: Matches `docs/system-architecture.md` §9.5 and §16; pgvector supports
hybrid semantic + metadata queries required for context packets; Redis Streams match
the documented event catalog and fan-out.

**Alternatives considered**:

- **Single SQLite for everything**: Fails horizontal scaling and concurrent write
  patterns for memory + eval history; acceptable only for mocked tests.
- **External-only vector DB**: Adds ops burden; pgvector keeps one operational
  surface for MVP.

---

## R-3: Agent execution model

**Decision**: **Subprocess** invocation of the `hermes` CLI (`hermes chat -q`) with
environment `HERMES_HOME` set per employee under
`$DATA_DIR/hermes_homes/{company_id}/{agent_id}/`, optional `--resume <session_id>`,
bounded **asyncio** semaphore for concurrent children, **SIGTERM** then **SIGKILL**
after `grace_sec` on cancel.

**Rationale**: Architecture §1 and §7 mandate no Hermes fork; subprocess is the
documented reliable integration. Session mapping persisted in execution-bridge store.

**Alternatives considered**:

- **ACP / JSON-RPC backend** (architecture §19): Better cancel and streaming; defer
  until REST path is stable; adapter swap behind same Paperclip HTTP contract.

---

## R-4: Degraded mode defaults

**Decision**:

- **Memory broker unavailable**: Execution bridge continues execution **without** shared
  context packet; log structured degradation; surface in response metadata for
  orchestration (aligns with architecture §17).
- **Policy engine unavailable**: **Fail closed** — reject execution with explicit
  error (architecture §17).
- **Eval engine unavailable**: Persist raw job result; **defer** evaluation to async
  retry or poll (architecture §17).

**Rationale**: Safety over availability for policy; observability over silent success
for memory; no duplicate completions (idempotency still enforced).

**Alternatives considered**:

- **Fail open on policy**: Unacceptable for governance requirements (spec FR-010–016).

---

## R-5: Testing stack

**Decision**: **pytest** for unit and integration tests; **httpx** AsyncClient for
service tests; contract checks via **schemathesis** or JSON Schema validation against
`contracts/` artifacts where practical; containerized **Compose** for e2e.

**Rationale**: Standard Python stack; matches multi-service HTTP boundaries in plan.

**Alternatives considered**:

- **Playwright-only e2e**: Useful for UI; insufficient for internal API contracts;
  complement later for Paperclip UI flows.

---

## R-6: Observability

**Decision**: **Structured JSON logging** with required correlation fields
(`run_id`, `task_id`, `company_id`, `agent_id`, `job_id`, `hermes_session_id` where
known); **OpenTelemetry** traces optional in MVP but hooks reserved; **Prometheus**
`/metrics` on each service (architecture §7.1).

**Rationale**: Constitution performance principle and spec FR-028/FR-029; architecture
traceability matrix §1.

---

## R-7: Monorepo upstream layout

**Decision**: **Git submodules** (or pinned subtrees) for `paperclip/` and
`hermes-agent/` with tags/commits recorded; execution bridge at **repository root**
(`src/org_adaptor/`, `migrations/`, root `pyproject.toml`); other custom code under
`memory-broker/`, `policy-engine/`, `eval-engine/`, `shared/`, `config/`,
`infrastructure/`, `tests/`, `docs/`.

**Rationale**: Requirements §3.1 and architecture §15; no fork of upstream products.

---

## Resolved clarifications

| Topic | Resolution |
|-------|------------|
| Performance numbers | Adopt spec FR-040 / requirements §6.2 as baseline budgets; validate in `tests/perf` or staging with recorded hardware profile |
| Concurrency per employee | **Semaphore 1** per `(company_id, agent_id)` in execution bridge unless operator config overrides (spec edge case) |
| Auth between services | API keys + HMAC headers MVP; mTLS tracked as Phase 4 hardening |
