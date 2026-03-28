---

description: "Task list for 001-platform-integration-spec (Super-Org platform)"
---

# Tasks: Super-Org AI Company Platform

**Input**: Design documents from `/specs/001-platform-integration-spec/`  
**Prerequisites**: [plan.md](./plan.md), [spec.md](./spec.md), [data-model.md](./data-model.md), [contracts/](./contracts/), [research.md](./research.md), [quickstart.md](./quickstart.md)

**Tests**: Per `.specify/memory/constitution.md`, each user story phase includes automated
tests aligned with spec FR-034–FR-037.

**Organization**: Phases follow spec user stories P1–P8 for independent delivery.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (different files, no blocking deps within phase)
- **[Story]**: [US1]–[US8] for user-story phases only
- Paths are relative to repository root unless noted

---

## Dependency graph (user stories)

```text
Phase 1 Setup → Phase 2 Foundational → ┬→ US1 (P1) ─┐
                                        ├→ US2 (P2) ─┤
                                        ├→ US3 (P3) ─┼→ Polish
                                        ├→ US4 (P4) ─┤
                                        ├→ US5 (P5) ─┤ (US5 extends US4)
                                        ├→ US6 (P6) ─┤
                                        ├→ US7 (P7) ─┤
                                        └→ US8 (P8) ─┘
```

**Recommended sequential MVP**: Complete through **US1** checkpoint first. **US5** depends
on memory-broker routes and tables from **US4**. **US6** can proceed after **US1** for
task eval wiring; skill/memory eval tasks logically follow **US4**/**US5**. **US7**
builds on event hooks from **US1** and clients from **US3**/**US4**/**US6**.

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: Monorepo scaffolding, packaging, lint/test config, Compose skeleton, config seeds

- [x] T001 Create service directory tree: `src/org_adaptor/` (execution bridge at repo root), `migrations/`, `memory-broker/src/memory_broker/`, `policy-engine/src/policy_engine/`, `eval-engine/src/eval_engine/`, `shared/src/shared/`, `tests/unit/`, `tests/contract/`, `tests/integration/`, `tests/e2e/` per `specs/001-platform-integration-spec/plan.md`
- [x] T002 Add root `README.md` linking `docs/system-architecture.md`, `specs/001-platform-integration-spec/quickstart.md`, and feature spec
- [x] T003 [P] Add `shared/pyproject.toml` declaring package `shared` under `shared/src`
- [x] T004 [P] Add root `pyproject.toml` for the `org_adaptor` package (execution bridge) with dependencies FastAPI, uvicorn, pydantic-settings, httpx, asyncpg or sqlalchemy
- [x] T005 [P] Add `memory-broker/pyproject.toml` matching stack in `specs/001-platform-integration-spec/research.md`
- [x] T006 [P] Add `policy-engine/pyproject.toml` matching stack in `specs/001-platform-integration-spec/research.md`
- [x] T007 [P] Add `eval-engine/pyproject.toml` matching stack in `specs/001-platform-integration-spec/research.md`
- [x] T008 [P] Add `ruff.toml` and pytest configuration in root `pyproject.toml` or `pytest.ini` at repository root
- [x] T009 [P] Add root `.env.example` (execution bridge + shared defaults), `memory-broker/.env.example`, `policy-engine/.env.example`, `eval-engine/.env.example`
- [x] T010 Add `docker-compose.yml` at repository root with postgres (pgvector image), redis, and services per `docs/system-architecture.md` §16.1 — execution bridge service name **`super-org`**, volume **`super-org-data`**
- [x] T011 [P] Add `infrastructure/docker/README.md` documenting build order and DATA_DIR volume for `hermes_homes/`
- [x] T012 Add executable `bootstrap.sh` at repository root running `docker compose up --build` (or documented equivalent)
- [x] T013 [P] Add `config/roles.yaml` from role template content in `docs/system-architecture.md` §5.1
- [x] T014 [P] Add `config/policies.yaml` with approval_classes from `docs/system-architecture.md` §8.2
- [x] T015 [P] Add `config/company-defaults.yaml` placeholder for MVP single-company settings
- [x] T016 [P] Add `.gitmodules` template or documented commands to pin `paperclip/` and `hermes-agent/` submodules per `docs/requirements.md` §3.1

**Checkpoint**: `docker compose config` validates; Python packages install editable

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Shared contracts in code, schema stubs, logging/metrics baseline, minimal runnable apps

**⚠️ CRITICAL**: No user story phase starts until this completes

- [x] T017 Implement `TaskPacket` dataclass and JSON serialization in `shared/src/shared/task_packet.py` aligned with `specs/001-platform-integration-spec/contracts/task-packet.schema.json`
- [x] T018 [P] Implement event envelope types and constants in `shared/src/shared/events.py` aligned with `specs/001-platform-integration-spec/contracts/event-envelope.schema.json`
- [x] T019 [P] Add `tests/unit/test_task_packet_schema.py` validating sample payloads against `specs/001-platform-integration-spec/contracts/task-packet.schema.json`
- [x] T020 [P] Add `tests/unit/test_event_envelope_schema.py` validating against `specs/001-platform-integration-spec/contracts/event-envelope.schema.json`
- [x] T021 Add execution-bridge job store schema SQL in `migrations/001_job_store.sql` per `specs/001-platform-integration-spec/data-model.md` (jobs, idempotency)
- [x] T022 [P] Add `memory-broker/migrations/001_memory_core.sql` for `memory_items`, `skill_assets`, `memory_snapshots` per `specs/001-platform-integration-spec/data-model.md`
- [x] T023 [P] Add `policy-engine/migrations/001_policy_audit.sql` for policy audit / decision log tables
- [x] T024 [P] Add `eval-engine/migrations/001_eval_core.sql` for evaluation history tables (or shared eval table if single DB chosen—document in migration header)
- [x] T025 [P] Implement structured logging helper requiring `run_id`, `company_id`, `agent_id`, `job_id` in `src/org_adaptor/observability/logging.py`
- [x] T026 [P] Implement structured logging helper in `memory-broker/src/memory_broker/observability/logging.py`
- [x] T027 [P] Implement structured logging helper in `policy-engine/src/policy_engine/observability/logging.py`
- [x] T028 [P] Implement structured logging helper in `eval-engine/src/eval_engine/observability/logging.py`
- [x] T029 Implement `src/org_adaptor/config.py` using pydantic-settings (DATA_DIR, DATABASE_URL, REDIS_URL, MEMORY_BROKER_URL, POLICY_ENGINE_URL, EVAL_ENGINE_URL)
- [x] T030 Implement FastAPI factory with `GET /healthz` and `GET /readyz` in `src/org_adaptor/main.py`
- [x] T031 [P] Implement FastAPI factory with health routes in `memory-broker/src/memory_broker/main.py`
- [x] T032 [P] Implement FastAPI factory with health routes in `policy-engine/src/policy_engine/main.py`
- [x] T033 [P] Implement FastAPI factory with health routes in `eval-engine/src/eval_engine/main.py`
- [x] T034 Add `shared/src/shared/event_publisher.py` abstract interface `publish(event_type, envelope)` for Redis Streams (stub implementation acceptable until US7)

**Checkpoint**: All four apps start locally; schemas apply to dev database; shared types import cleanly

---

## Phase 3: User Story 1 — Assign work and receive result (Priority: P1) 🎯 MVP

**Goal**: Idempotent synchronous execute, Hermes subprocess, cancel, job status, async stub  
**Independent Test**: Single task → terminal result; duplicate `Idempotency-Key` → cached result, no second spawn (spec US1)

### Tests for User Story 1

- [x] T035 [P] [US1] Add contract tests for execute request/response fields in `tests/contract/test_org_adaptor_execute_contract.py` vs `specs/001-platform-integration-spec/contracts/org-adaptor-execute.md`
- [x] T036 [US1] Add integration test idempotent replay in `tests/integration/test_us1_execute_idempotent.py` using FastAPI TestClient and mocked `hermes_runner`

### Implementation for User Story 1

- [x] T037 [US1] Implement SQLite/Postgres job persistence in `src/org_adaptor/persistence/job_store.py` (load/save terminal result by idempotency key)
- [x] T038 [US1] Implement `src/org_adaptor/services/hermes_runner.py` (`asyncio.create_subprocess_exec`, timeout, stdout/stderr capture)
- [x] T039 [US1] Implement `src/org_adaptor/services/usage_parser.py` to extract session id and token usage from Hermes output
- [x] T040 [US1] Implement `POST /v1/execute` in `src/org_adaptor/api/routes/execute.py` wiring idempotency → policy stub allow-all → runner (temporary) → response JSON per contract
- [x] T041 [US1] Implement `POST /v1/jobs/{job_id}/cancel` and `GET /v1/jobs/{job_id}` in `src/org_adaptor/api/routes/jobs.py`
- [x] T042 [US1] Implement `POST /v1/execute/async` returning 202 in `src/org_adaptor/api/routes/execute_async.py` (queue stub acceptable)
- [x] T043 [US1] Add stable HTTP error JSON shape `{ "error": { "code", "message", "detail" } }` in `src/org_adaptor/api/errors.py`

**Checkpoint**: US1 independent test passes without employee registry (use hardcoded paths in test only)

---

## Phase 4: User Story 2 — Persistent employee identity (Priority: P2)

**Goal**: Employee registry, role templates, HERMES_HOME layout, session resume, per-agent concurrency  
**Independent Test**: Two sequential executes reuse `hermes_session_id`; paths isolated per agent (spec US2)

### Tests for User Story 2

- [ ] T044 [P] [US2] Add unit tests for employee row mapping in `tests/unit/test_employee_registry.py`
- [ ] T045 [US2] Add integration test session resume across two calls in `tests/integration/test_us2_session_resume.py`

### Implementation for User Story 2

- [ ] T046 [US2] Add `migrations/002_employees.sql` for `employees` table per `specs/001-platform-integration-spec/data-model.md`
- [ ] T047 [US2] Implement `src/org_adaptor/services/employee_registry.py` (CRUD by `company_id` + `paperclip_agent_id`)
- [ ] T048 [US2] Implement `src/org_adaptor/services/role_templates.py` loading `config/roles.yaml`
- [ ] T049 [US2] Implement `src/org_adaptor/services/hermes_home_init.py` ensuring `HERMES_HOME` tree and rendered `SOUL.md`
- [ ] T050 [US2] Implement `src/org_adaptor/services/concurrency.py` semaphore 1 per `(company_id, agent_id)` around runner
- [ ] T051 [US2] Refactor execute flow into `src/org_adaptor/services/job_service.py` (lookup employee → build TaskPacket → runner)

**Checkpoint**: US2 tests pass; US1 still passes

---

## Phase 5: User Story 3 — Governance before side effects (Priority: P3)

**Goal**: Policy evaluate, tool/budget/approval/scope/injection gates, fail closed, overrides, audit  
**Independent Test**: Hard approval returns 202 without spawn; budget exceeded returns structured denial (spec US3)

### Tests for User Story 3

- [ ] T052 [P] [US3] Add contract tests for policy evaluate JSON in `tests/contract/test_policy_evaluate_contract.py`
- [ ] T053 [US3] Add integration test blocking spawn when policy returns hard approval in `tests/integration/test_us3_policy_blocks.py`

### Implementation for User Story 3

- [ ] T054 [US3] Implement `policy-engine/src/policy_engine/config.py` and load `config/policies.yaml`
- [ ] T055 [US3] Implement `policy-engine/src/policy_engine/services/tool_policy.py` resolving allowed toolsets by role
- [ ] T056 [US3] Implement `policy-engine/src/policy_engine/services/budget_policy.py`
- [ ] T057 [US3] Implement `policy-engine/src/policy_engine/services/action_classifier.py` (A/B/C)
- [ ] T058 [US3] Implement `policy-engine/src/policy_engine/services/scope_validator.py`
- [ ] T059 [US3] Implement `policy-engine/src/policy_engine/services/injection_scanner.py`
- [ ] T060 [US3] Implement `POST /v1/policy/evaluate` in `policy-engine/src/policy_engine/api/routes/evaluate.py`
- [ ] T061 [US3] Implement override routes in `policy-engine/src/policy_engine/api/routes/overrides.py` per `docs/system-architecture.md` §8.3
- [ ] T062 [US3] Implement `policy-engine/src/policy_engine/services/audit_log.py` append-only persistence
- [ ] T063 [US3] Implement `src/org_adaptor/services/policy_client.py` (httpx async client)
- [ ] T064 [US3] Integrate policy pre-flight into `src/org_adaptor/services/job_service.py` (fail closed on policy engine error per `research.md` R-4)

**Checkpoint**: US3 tests pass; policy unavailable rejects execute

---

## Phase 6: User Story 4 — Shared company memory (Priority: P4)

**Goal**: Post-run collection, classification, dedup, embed, context packet, approval gate, degraded adaptor path  
**Independent Test**: New MEMORY.md delta ingested; context packet returns ranked snippets within budget; private not leaked (spec US4)

### Tests for User Story 4

- [ ] T065 [P] [US4] Add contract test for context-packet request/response in `tests/contract/test_memory_context_packet_contract.py`
- [ ] T066 [US4] Add integration test collector diff in `tests/integration/test_us4_memory_collect.py` with fixture `HERMES_HOME` files

### Implementation for User Story 4

- [ ] T067 [US4] Implement `memory-broker/src/memory_broker/config.py` with DATABASE_URL and embedding provider settings
- [ ] T068 [US4] Implement `memory-broker/src/memory_broker/services/collector.py` (parse `MEMORY.md` on `\n§\n`, diff snapshot per `docs/system-architecture.md` §9.2)
- [ ] T069 [US4] Implement `memory-broker/src/memory_broker/services/classifier.py` (scope, sensitivity, type)
- [ ] T070 [US4] Implement `memory-broker/src/memory_broker/services/dedup.py` (hash + similarity threshold)
- [ ] T071 [US4] Implement `memory-broker/src/memory_broker/services/embedder.py` (provider client)
- [ ] T072 [US4] Implement `POST /v1/memory/context-packet` in `memory-broker/src/memory_broker/api/routes/context_packet.py`
- [ ] T073 [US4] Implement `GET /v1/memory/search` in `memory-broker/src/memory_broker/api/routes/search.py`
- [ ] T074 [US4] Implement `memory-broker/src/memory_broker/services/approval_gate.py` for draft→published transitions
- [ ] T075 [US4] Implement `src/org_adaptor/services/memory_client.py` with try/except setting `degraded` field on execute response when broker unavailable

**Checkpoint**: US4 tests pass; execute works with broker down showing degraded metadata

---

## Phase 7: User Story 5 — Skill promotion and distribution (Priority: P5)

**Goal**: Skill catalog, evaluation hooks, file distribution to `skills/company-shared/`  
**Independent Test**: Published skill copied to second employee home; deprecated not active (spec US5)

### Tests for User Story 5

- [ ] T076 [US5] Add integration test skill file distribution in `tests/integration/test_us5_skill_distribute.py`

### Implementation for User Story 5

- [ ] T077 [US5] Implement `GET /v1/skills/catalog` and `GET /v1/skills/{id}` in `memory-broker/src/memory_broker/api/routes/skills.py`
- [ ] T078 [US5] Implement `memory-broker/src/memory_broker/services/skill_distributor.py` writing `SKILL.md` under target `HERMES_HOME/skills/company-shared/`
- [ ] T079 [US5] Extend `memory-broker/src/memory_broker/services/collector.py` to detect new/changed `skills/**/SKILL.md` by content hash
- [ ] T080 [US5] Wire skill promotion decisions from `approval_gate` after eval-engine callbacks (hook in broker or worker task)

**Checkpoint**: US5 test passes; depends on US4 tables and collector

---

## Phase 8: User Story 6 — Quality evaluation (Priority: P6)

**Goal**: Task/skill/memory evaluation APIs and persistence; post-run invoke from adaptor  
**Independent Test**: Eval history returns records filtered by agent (spec US6)

### Tests for User Story 6

- [ ] T081 [P] [US6] Add contract test `POST /v1/eval/task` in `tests/contract/test_eval_task_contract.py`
- [ ] T082 [US6] Add integration test eval persistence in `tests/integration/test_us6_eval_history.py`

### Implementation for User Story 6

- [ ] T083 [US6] Implement `eval-engine/src/eval_engine/config.py`
- [ ] T084 [US6] Implement `eval-engine/src/eval_engine/services/task_evaluator.py` (LLM judge optional stub with deterministic heuristic for tests)
- [ ] T085 [US6] Implement `eval-engine/src/eval_engine/services/skill_evaluator.py`
- [ ] T086 [US6] Implement `eval-engine/src/eval_engine/services/memory_evaluator.py`
- [ ] T087 [US6] Implement `POST /v1/eval/task`, `/eval/skill`, `/eval/memory` routes under `eval-engine/src/eval_engine/api/routes/`
- [ ] T088 [US6] Implement `GET /v1/eval/history` in `eval-engine/src/eval_engine/api/routes/history.py`
- [ ] T089 [US6] Implement `src/org_adaptor/services/eval_client.py` fire-and-forget with retry queue stub per `research.md` R-4

**Checkpoint**: US6 tests pass; completed jobs create eval rows

---

## Phase 9: User Story 7 — Observable, restart-safe operations (Priority: P7)

**Goal**: Redis Streams events, Prometheus metrics, stale job reconciler, correlation across logs  
**Independent Test**: `hermes.job.completed` emitted with `run_id` correlation; stale running job times out once (spec US7)

### Tests for User Story 7

- [ ] T090 [P] [US7] Add unit test log injection fields in `tests/unit/test_correlation_logging.py`
- [ ] T091 [US7] Add integration test event publish on completion in `tests/integration/test_us7_event_bus.py`

### Implementation for User Story 7

- [ ] T092 [US7] Implement `shared/src/shared/redis_streams.py` concrete publisher (Redis Streams XADD)
- [ ] T093 [US7] Replace stub in `src/org_adaptor/services/events.py` emitting catalog from `docs/system-architecture.md` §11.1
- [ ] T094 [P] [US7] Add `GET /metrics` Prometheus handlers in `src/org_adaptor/observability/metrics.py`, `memory-broker/src/memory_broker/observability/metrics.py`, `policy-engine/src/policy_engine/observability/metrics.py`, `eval-engine/src/eval_engine/observability/metrics.py`
- [ ] T095 [US7] Implement `src/org_adaptor/services/job_reconciler.py` marking stale `running` jobs failed after timeout
- [ ] T096 [US7] Schedule reconciler on startup background task in `src/org_adaptor/main.py`

**Checkpoint**: US7 tests pass; metrics endpoint scrape succeeds

---

## Phase 10: User Story 8 — One-company MVP bootstrap (Priority: P8)

**Goal**: Compose stack matches quickstart; documented developer path; e2e smoke  
**Independent Test**: New developer follows `specs/001-platform-integration-spec/quickstart.md` through P1 scenario (spec US8)

### Tests for User Story 8

- [ ] T097 [US8] Add `tests/e2e/test_quickstart_smoke.py` automating health checks and a mocked execute path (or mark slow if full Compose)

### Implementation for User Story 8

- [ ] T098 [US8] Finalize `docker-compose.yml` build contexts, volumes for `DATA_DIR` and workspaces, service env wiring per `specs/001-platform-integration-spec/quickstart.md`
- [ ] T099 [US8] Add `docs/guides/local-setup.md` mirroring quickstart steps and troubleshooting
- [ ] T100 [US8] Add `docker-compose.dev.yml` or documented override for root execution-bridge hot reload per spec US8 acceptance scenario 2
- [ ] T101 [US8] Verify `bootstrap.sh` idempotent and document submodule pins in root `README.md`

**Checkpoint**: US8 e2e or documented manual run succeeds

---

## Phase 11: Polish & Cross-Cutting Concerns

**Purpose**: Docs, security hardening notes, performance characterization hooks

- [ ] T102 [P] Add `docs/adr/002-cli-integration-and-events.md` recording subprocess choice and event bus (pointer to `specs/001-platform-integration-spec/research.md`)
- [ ] T103 [P] Add `tests/e2e/README.md` describing required env vars and Compose profile
- [ ] T104 Add performance characterization checklist in `docs/guides/performance-budgets.md` mapping spec FR-040 to measurement commands
- [ ] T105 [P] Security pass: ensure secrets never logged in `src/org_adaptor/services/hermes_runner.py` and policy client
- [ ] T106 Run full `specs/001-platform-integration-spec/checklists/requirements.md` review against updated behavior
- [ ] T107 Execute manual validation of `specs/001-platform-integration-spec/quickstart.md` and capture gaps in `specs/001-platform-integration-spec/quickstart.md` changelog section

---

## Dependencies & Execution Order

### Phase Dependencies

- **Phase 1** → **Phase 2** → **Phases 3–10** (US1–US8) → **Phase 11**
- **US5** requires **US4** memory-broker core
- **US6** can start after **US1**; skill/memory eval routes most useful after **US4**/**US5**
- **US7** requires **US1** emit points; Redis from Phase 2

### Parallel opportunities

- T003–T007, T008–T009, T013–T016 parallel in Phase 1
- T018–T020, T022–T024, T025–T028 parallel in Phase 2
- Per-story [P] tests parallel; independent services (policy vs memory) across different developers after Phase 2

---

## Parallel example: User Story 4

```bash
# Parallel tests:
# tests/contract/test_memory_context_packet_contract.py
# (run separately from integration that needs DB fixtures)

# Parallel service files:
# memory-broker/src/memory_broker/services/classifier.py
# memory-broker/src/memory_broker/services/dedup.py
```

---

## Implementation strategy

### MVP first (US1 only)

1. Phase 1 + Phase 2  
2. Phase 3 (US1) + checkpoint  
3. Demo idempotent execute

### Incremental delivery

1. US1 → US2 (identity) → US3 (governance) → US4 (memory) → US5 (skills) → US6 (eval) → US7 (observability) → US8 (bootstrap) → Polish  

### Task counts (approximate)

| Phase | Tasks | Notes |
|-------|-------|-------|
| Setup | 16 | T001–T016 |
| Foundational | 18 | T017–T034 |
| US1 | 9 | T035–T043 |
| US2 | 8 | T044–T051 |
| US3 | 13 | T052–T064 |
| US4 | 11 | T065–T075 |
| US5 | 5 | T076–T080 |
| US6 | 9 | T081–T089 |
| US7 | 7 | T090–T096 |
| US8 | 5 | T097–T101 |
| Polish | 6 | T102–T107 |
| **Total** | **107** | |

---

## Notes

- Each `[USn]` task maps to spec.md User Story n  
- Contract tests should import JSON Schema from `specs/001-platform-integration-spec/contracts/`  
- Keep Hermes binary path configurable via root app / `src/org_adaptor/config.py` for CI vs local  
- When implementation diverges from plan, update `plan.md` and contracts in the same change set per constitution
