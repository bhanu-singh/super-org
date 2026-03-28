# Implementation Plan: Super-Org AI Company Platform

**Branch**: `001-platform-integration-spec` | **Date**: 2025-03-27 | **Spec**:
[spec.md](./spec.md)  
**Input**: Feature specification from
`/specs/001-platform-integration-spec/spec.md`

## Summary

Deliver the **super-org** supervisor monorepo: an **execution bridge** (Compose service
**`super-org`**, Python package `org_adaptor`) from
the vendor orchestration plane to **Hermes** workers, plus **memory-broker**,
**policy-engine**, and **eval-engine** services, **shared** contracts, **config** role
templates, **infrastructure** for Compose/Kubernetes, and **tests** covering unit,
contract, integration, and e2e paths. The platform satisfies spec user stories P1–P8
(idempotent execution, persistent employees, governance, shared memory, skills,
evaluation, observability, local bootstrap) without forking upstream orchestration or
agent products. Technical choices are consolidated in [research.md](./research.md);
persistence and API shapes in [data-model.md](./data-model.md) and
[contracts/](./contracts/).

## Technical Context

**Language/Version**: Python 3.12+ (execution bridge at repo root as `org_adaptor`
package, memory-broker, policy-engine, eval-engine, shared package)  
**Primary Dependencies**: FastAPI, uvicorn, pydantic / pydantic-settings, httpx,
SQLAlchemy 2.x or asyncpg + databases, Redis client (Streams), prometheus-client  
**Storage**: PostgreSQL 17 + pgvector (memory broker primary; optional shared cluster
with per-service DB); Redis 7 (event bus); SQLite (root job store MVP single-node)
or PostgreSQL for multi-replica execution bridge; filesystem `DATA_DIR` for
`hermes_homes/` and workspaces  
**Testing**: pytest, pytest-asyncio, httpx ASGI client, JSON Schema validation against
`contracts/`, Docker Compose for integration/e2e  
**Target Platform**: Linux containers (local Compose, Kubernetes prod); dev on macOS
with Docker Desktop acceptable  
**Project Type**: Multi-service backend + git submodules for upstream UI/runtime  
**Performance Goals** (from spec FR-040): dispatch to agent start **under 5 seconds**
local reference; first partial update simple tasks **under 30 seconds** (P90 target in
validation); context packet build **under 500 ms** P95 at normal load; validate on documented
hardware profile in CI perf job or manual characterization — **unverified until
metrics pipeline exists**  
**Constraints**: ≤10 concurrent Hermes children per MVP sizing (spec FR-041); bounded
subprocess pool (semaphore); no unbounded in-memory queues; policy **fail closed** if
policy-engine unavailable; memory broker optional path **degraded** not silent;
correlation IDs on all logs (`run_id`, `task_id`, `company_id`, `agent_id`, `job_id`,
`hermes_session_id`)  
**Scale/Scope**: One company MVP; three role archetypes (executive, engineer,
researcher); horizontal scale-out for stateless HTTP tiers behind shared DB/Redis;
multi-company hardening in later phase per requirements roadmap

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

Per `.specify/memory/constitution.md`:

| Gate | Status (pre-design) | Evidence |
|------|---------------------|----------|
| Code quality | Pass | Scoped monorepo layout; explicit contracts in `contracts/`; degradation explicit in research R-4 and adaptor contract |
| Testing | Pass | Plan mandates pytest + contract validation + Compose integration; critical paths enumerated in spec FR-034–037 |
| UX consistency | Pass | HTTP error envelope and stable `error.code` values required in `org-adaptor-execute.md`; operator-facing refusal reasons in spec SC-010 |
| Performance | Pass | Budgets stated above; hot paths (execute dispatch, context packet, collector diff) called out in research; instrumentation via `/metrics` + structured logs |

### Post–Phase 1 re-evaluation

| Gate | Status | Evidence |
|------|--------|----------|
| Code quality | Pass | [data-model.md](./data-model.md) + JSON Schemas versioned under `contracts/`; TaskPacket single canonical shape |
| Testing | Pass | quickstart defines smoke order mapping to P1/P3/P4; contract artifacts enable automated compatibility checks |
| UX consistency | Pass | Degraded mode surfaced via `degraded` object in execute response contract |
| Performance | Pass | No unbounded fan-out in design: per-employee concurrency semaphore; broker retrieval bounded by token budget in architecture |

## Project Structure

### Documentation (this feature)

```text
specs/001-platform-integration-spec/
├── plan.md
├── research.md
├── data-model.md
├── quickstart.md
├── contracts/
│   ├── README.md
│   ├── org-adaptor-execute.md
│   ├── task-packet.schema.json
│   └── event-envelope.schema.json
├── spec.md
├── checklists/
└── tasks.md              # Phase 2: /speckit.tasks
```

### Source Code (repository root)

Aligned with `docs/system-architecture.md` §15:

```text
super-org/                     # repository root = execution bridge (Paperclip → Hermes)
├── pyproject.toml
├── Dockerfile
├── migrations/
├── src/org_adaptor/
├── paperclip/                 # submodule (pinned)
├── hermes-agent/              # submodule (pinned)
├── memory-broker/
│   └── src/memory_broker/
├── policy-engine/
│   └── src/policy_engine/
├── eval-engine/
│   └── src/eval_engine/
├── shared/
│   └── src/shared/
├── config/
│   ├── roles.yaml
│   ├── policies.yaml
│   └── company-defaults.yaml
├── infrastructure/
│   ├── docker/
│   ├── kubernetes/
│   └── scripts/
├── docs/                      # existing architecture + guides
└── tests/
    ├── unit/
    ├── contract/
    ├── integration/
    └── e2e/
```

**Structure Decision**: **Multi-package Python monorepo** with the **execution bridge
at repository root** (`src/org_adaptor/`, root `pyproject.toml` / `Dockerfile`), three
sibling HTTP services in their own directories, one shared library for `TaskPacket`,
events, and constants, vendor code only as submodules. Tests live at repo root under
`tests/` mirroring service boundaries.

## Complexity Tracking

> **Fill ONLY if Constitution Check has violations that must be justified**

No entries — the multi-service split is required by the specification (distinct policy,
memory, and evaluation concerns) and matches documented architecture; it is not an
incidental complexity violation.

## Phase 0: Research (complete)

All items resolved in [research.md](./research.md). No remaining NEEDS CLARIFICATION.

## Phase 1: Design (complete)

| Deliverable | Path |
|-------------|------|
| Data model | [data-model.md](./data-model.md) |
| Contracts | [contracts/](./contracts/) |
| Operator quickstart | [quickstart.md](./quickstart.md) |

## Next phase

Run **`/speckit.tasks`** to generate `tasks.md` from this plan and the feature spec.
