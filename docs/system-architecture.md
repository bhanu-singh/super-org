# System architecture: Paperclip + Hermes AI company platform

Single end-to-end architecture for the **super-org** platform. Covers the **execution bridge** (REST Paperclip-facing service; Docker Compose service name **`super-org`**), **memory broker**, **policy engine**, **evaluation engine**, **event bus**, **role model**, **task packet**, **deployment**, and the **full monorepo layout**. Neither **[Paperclip](https://github.com/paperclipai/paperclip)** nor **[Hermes](https://github.com/NousResearch/hermes-agent)** requires source changes.

Companion documents: [paperclip-hermes-integration.md](./paperclip-hermes-integration.md) (responsibility split and control matrix), [requirements.md](./requirements.md) (full requirements).

---

## Table of contents

| # | Section | Focus |
|---|---------|-------|
| 1 | [Design constraints](#1-design-constraints) | No-fork, traceability |
| 2 | [System context diagram](#2-system-context-diagram) | All services, data flows |
| 3 | [Hermes internals baseline](#3-hermes-internals-baseline) | Memory, skills, HERMES_HOME |
| 4 | [Identifier model](#4-identifier-model) | Sessions, tasks, runs, idempotency |
| 5 | [Role model and employee registry](#5-role-model-and-employee-registry) | Templates, identity mapping |
| 6 | [Task packet](#6-task-packet) | Canonical internal schema |
| 7 | [Execution bridge](#7-execution-bridge) | REST API, runner, Hermes spawn |
| 8 | [Policy engine](#8-policy-engine) | Governance, approvals, overrides |
| 9 | [Memory broker](#9-memory-broker) | Collection, classification, storage, retrieval, distribution |
| 10 | [Evaluation engine](#10-evaluation-engine) | Task scoring, skill eval, memory quality |
| 11 | [Event bus](#11-event-bus) | Internal events and contracts |
| 12 | [End-to-end task lifecycle](#12-end-to-end-task-lifecycle) | Steps 1–13 sequence |
| 13 | [Memory sharing: complete flow](#13-memory-sharing-complete-flow) | Collection → promotion → injection |
| 14 | [Reverse path: Hermes → Paperclip](#14-reverse-path-hermes--paperclip) | Direct API calls |
| 15 | [Monorepo layout](#15-monorepo-layout) | Full directory tree |
| 16 | [Deployment](#16-deployment) | Compose, Kubernetes, split topology |
| 17 | [Failure modes](#17-failure-modes) | Error handling |
| 18 | [Paperclip configuration](#18-paperclip-configuration-no-code-changes) | HTTP adapter setup |
| 19 | [Future: ACP backend](#19-future-acp-backend) | Structured RPC option |
| 20 | [Requirements coverage matrix](#20-requirements-coverage-matrix) | Gap closure |

---

## 1. Design constraints

| Constraint | Approach |
|------------|----------|
| No Paperclip fork | Configure agent `adapterType: http` with execution bridge base URL + auth (e.g. `http://super-org:8080` on Compose network) |
| No Hermes fork | Subprocess: `hermes` binary + env (`HERMES_HOME`, `PAPERCLIP_*`, tool/model flags) |
| Production-ready | Structured logging, metrics, graceful shutdown, timeouts, idempotency, health checks |
| Traceability | Correlate `run_id`, `task_id`, `company_id`, `agent_id`, `job_id`, `hermes_session_id` across all services |

---

## 2. System context diagram

```mermaid
flowchart TB
  subgraph operators [Operators]
    UI[Paperclip_UI]
  end

  subgraph paperclip_plane [Paperclip_control_plane]
    PC_API[Paperclip_API]
    PC_HB[Heartbeat_scheduler]
    PC_HTTP[HTTP_adapter_client]
  end

  subgraph adaptor_plane [Execution_bridge_super_org]
    GW[FastAPI_gateway]
    AUTH[Auth]
    DISPATCH[Job_dispatcher]
    MAP[Session_mapper]
    RUN[Hermes_runner]
    JOB_STORE[(Job_store)]
  end

  subgraph platform_services [Platform_services]
    PE[Policy_engine]
    MB[Memory_broker]
    EV[Eval_engine]
    EB[Event_bus_Redis]
  end

  subgraph hermes_plane [Hermes_employees]
    HM_CLI[hermes_CLI]
    HM_HOME[HERMES_HOME_per_agent]
  end

  subgraph storage [Shared_storage]
    PG[(PostgreSQL_pgvector)]
    REDIS[(Redis)]
  end

  UI --> PC_API
  PC_HB --> PC_HTTP
  PC_HTTP -->|HTTPS_POST| GW
  GW --> AUTH --> DISPATCH
  DISPATCH --> MAP
  DISPATCH --> JOB_STORE
  DISPATCH --> PE
  DISPATCH --> MB
  DISPATCH --> RUN
  RUN --> HM_CLI --> HM_HOME
  RUN -->|result| DISPATCH
  DISPATCH --> EV
  DISPATCH --> EB
  RUN -.->|async callback| PC_API
  GW -.-> EB
  PE --> PG
  MB --> PG
  EV --> PG
  EB --> REDIS
```

**Data flow summary**

1. Paperclip heartbeat triggers the HTTP adapter, which POSTs to the **execution bridge** (`super-org` Compose service).
2. Execution bridge checks **policy engine** (budget, tool allowlist, approval class).
3. Execution bridge fetches a **memory context packet** from the broker.
4. Execution bridge builds a `TaskPacket`, writes context files, spawns `hermes chat -q`.
5. Hermes runs, writes to `MEMORY.md`, `skills/`, `state.db` under its `HERMES_HOME`.
6. Execution bridge captures result, posts to **evaluation engine**, triggers **memory collection**.
7. Memory broker classifies, deduplicates, embeds, evaluates, and promotes knowledge.
8. Published skills are distributed to other agents' `HERMES_HOME` directories.
9. All transitions publish events to the **event bus**.

---

## 3. Hermes internals baseline

### 3.1 HERMES_HOME per employee

Each Paperclip agent gets an isolated `HERMES_HOME` (set by the execution bridge via env):

```text
$DATA_DIR/hermes_homes/{company_id}/{agent_id}/
├── config.yaml          # model, toolsets, memory settings
├── .env                 # API keys (injected by secrets manager)
├── SOUL.md              # persona / role instructions
├── state.db             # SQLite: sessions, messages, messages_fts (FTS5)
├── memories/
│   ├── MEMORY.md        # agent-curated notes (delimiter: \n§\n between entries)
│   └── USER.md          # user/company profile the agent builds over time
├── skills/              # SKILL.md per skill (YAML frontmatter + markdown body)
│   ├── .bundled_manifest
│   ├── .hub/lock.json
│   └── <category>/<skill-name>/SKILL.md
├── sessions/
├── logs/
├── cron/
└── sandboxes/
```

### 3.2 Memory lifecycle inside Hermes

| Mechanism | Trigger | Storage | Extraction surface |
|-----------|---------|---------|-------------------|
| `memory` tool (`add`/`replace`/`remove`) | Agent decides or **memory nudge** fires (every N user turns) | `memories/MEMORY.md` — `\n§\n`-delimited plain text entries | Read the file; parse on delimiter |
| `USER.md` | Same tool, `target=user` | `memories/USER.md` | Same |
| `session_search` (FTS5) | Agent searches past conversations | `state.db` → `messages_fts` virtual table | `SessionDB.search_messages()` or raw SQL |
| `SessionDB.export_session/export_all` | Programmatic | Returns dicts with messages | Python API or direct SQLite read |
| `flush_memories` | Before context compression | One-shot LLM call writes to `MEMORY.md` | Same as memory tool |
| `skill_manage` (create/patch) | Agent decides after complex task (guided by system prompt) | `skills/<category>/<name>/SKILL.md` | Read the file tree |

### 3.3 Skill lifecycle inside Hermes

| Stage | How | File |
|-------|-----|------|
| **Create** | Agent calls `skill_manage(action="create")` | Writes `SKILL.md` under `skills/` |
| **Use** | System prompt has skill index; agent calls `skill_view(name)` to load | Read from `skills/` |
| **Improve** | Agent calls `skill_manage(action="patch"/"edit")` when skill is stale | Overwrites `SKILL.md` in place |
| **Hub install** | `/skills install owner/repo/skill` | Downloaded to `skills/`, tracked in `.hub/lock.json` |

**Key insight**: both memory and skills are **plain files on disk** under a per-agent home directory with no shared state across agents. Sharing requires an **external broker** that reads, evaluates, and distributes.

---

## 4. Identifier model

These IDs appear in logs, DB rows, and HTTP headers across all services.

| ID | Owner | Meaning | Usage |
|----|--------|---------|-------|
| `company_id` | Paperclip | Multi-tenant company | Namespace for quotas, paths, secrets; required on every request |
| `agent_id` | Paperclip | Stable employee | Maps to `HERMES_HOME`: `{data_dir}/hermes_homes/{company_id}/{agent_id}` |
| `run_id` | Paperclip | Single heartbeat execution | Primary correlation key; idempotency dedup |
| `task_id` / `issue_id` | Paperclip | Assigned issue | Injected into prompt and `PAPERCLIP_TASK_ID`; may be null for idle heartbeats |
| `job_id` | Execution bridge | Internal execution record | UUIDv7; returned in response; used for cancel |
| `hermes_session_id` | Hermes | CLI session persistence | Stored in execution-bridge DB keyed by `(company_id, agent_id)`; passed as `--resume <id>` |
| `idempotency_key` | Client | Duplicate POST dedup | Header `Idempotency-Key: {run_id}` |

**Session policy**

- **One Hermes session per Paperclip agent** (recommended): resume the same `hermes_session_id` across heartbeats so memory and skills accumulate per employee.
- **One session per task** (strict isolation): new session per `task_id`; higher cold-start cost, cleaner isolation for sensitive work.

Persist `(company_id, agent_id) → hermes_session_id` in the execution-bridge store; update when Hermes creates a new session.

---

## 5. Role model and employee registry

### 5.1 Role template schema

```yaml
roles:
  ceo:
    display_name: "CEO / Executive"
    autonomy_level: "high"
    toolsets: ["web", "file"]
    disabled_toolsets: ["terminal", "browser", "code_execution"]
    model: "anthropic/claude-sonnet-4"
    max_iterations: 30
    approval_class_override:
      production_deploy: "C_hard"
      publish_company_memory: "C_hard"
    memory_permissions:
      read: ["company", "team:executive"]
      write: ["private", "team:executive"]
    escalation_target: null
    soul_template: |
      You are the CEO of {{company_name}}.
      Focus on strategy, delegation, and high-level decisions.
      Do NOT write code or deploy anything directly.
    context_files: ["company_goals.md", "org_chart.md"]

  cto:
    display_name: "CTO / Technical Lead"
    autonomy_level: "high"
    toolsets: ["terminal", "file", "web"]
    disabled_toolsets: ["browser"]
    model: "anthropic/claude-sonnet-4"
    max_iterations: 50
    memory_permissions:
      read: ["company", "team:engineering"]
      write: ["private", "team:engineering"]
    escalation_target: "ceo"
    soul_template: |
      You are the CTO of {{company_name}}.
      Focus on architecture, code review, and technical direction.

  engineer:
    display_name: "Software Engineer"
    autonomy_level: "medium"
    toolsets: ["terminal", "file", "web", "browser", "code_execution"]
    model: "anthropic/claude-sonnet-4"
    max_iterations: 50
    memory_permissions:
      read: ["company", "team:engineering", "private"]
      write: ["private", "team:engineering"]
    escalation_target: "cto"

  marketer:
    display_name: "Marketing Lead"
    autonomy_level: "medium"
    toolsets: ["web", "file", "browser"]
    disabled_toolsets: ["terminal", "code_execution"]
    model: "anthropic/claude-sonnet-4"
    max_iterations: 30
    memory_permissions:
      read: ["company", "team:marketing"]
      write: ["private", "team:marketing"]
    escalation_target: "ceo"

  researcher:
    display_name: "Researcher"
    autonomy_level: "low"
    toolsets: ["web", "file"]
    disabled_toolsets: ["terminal", "code_execution", "browser"]
    model: "anthropic/claude-sonnet-4"
    max_iterations: 40
    memory_permissions:
      read: ["company", "team:research"]
      write: ["private", "team:research"]
    escalation_target: "cto"
```

### 5.2 Employee registry (stable identity mapping)

```sql
CREATE TABLE employees (
  id                 UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  company_id         UUID NOT NULL,
  paperclip_agent_id UUID NOT NULL,
  role               TEXT NOT NULL,
  display_name       TEXT NOT NULL,
  hermes_home        TEXT NOT NULL,
  hermes_session_id  TEXT,
  model              TEXT,
  tool_policy_set    TEXT NOT NULL,
  memory_scope       TEXT NOT NULL,
  status             TEXT NOT NULL DEFAULT 'active',
  created_at         TIMESTAMPTZ DEFAULT now(),
  updated_at         TIMESTAMPTZ DEFAULT now(),
  UNIQUE(company_id, paperclip_agent_id)
);
```

### 5.3 How role templates flow into Hermes

When the execution bridge receives a job:

1. Look up `employee` by `(company_id, agent_id)`.
2. Load role template from `config/roles.yaml`.
3. Set `HERMES_HOME` → `employee.hermes_home`.
4. Write `SOUL.md` from `soul_template` (rendered with company vars) if not yet initialized.
5. Set `hermes.enabled_toolsets` from role `toolsets`.
6. Set `hermes.model` from role `model`.
7. Set `hermes.max_iterations` from role.
8. Build `context_files` list: role-specified files + memory broker context packet.
9. Pass `memory_permissions` to memory broker for scoped retrieval.

---

## 6. Task packet

The canonical internal schema used inside the execution bridge (`org_adaptor` package):

```python
@dataclass
class TaskPacket:
    job_id: UUID
    company_id: UUID
    agent_id: UUID
    task_id: UUID | None
    employee_role: str
    employee_instance_id: UUID

    # Goal context
    company_goal: str | None
    project_goal: str | None
    task_goal: str

    # Constraints
    budget_limit_usd: float | None
    time_limit_sec: int
    approval_mode: str           # "auto", "soft", "hard"
    max_iterations: int

    # Memory context
    private_memory_refs: list[UUID]
    team_memory_refs: list[UUID]
    company_memory_refs: list[UUID]

    # Workspace
    workspace_path: str
    workspace_branch: str | None

    # Requested outputs
    requested_outputs: list[str]  # ["summary", "artifact_links", "status",
                                  #  "cost_breakdown", "candidate_skills"]

    # Hermes-specific
    hermes_session_id: str | None
    hermes_model: str
    hermes_toolsets: list[str]
    hermes_context_files: list[str]
    hermes_prompt_template: str
    hermes_extra_args: list[str]

    # Paperclip passthrough
    paperclip_env: dict[str, str]
```

---

## 7. Execution bridge

### 7.1 REST API (Paperclip → adaptor)

#### `POST /v1/execute` (synchronous)

**Headers**

- `Authorization: Bearer <adaptor_api_key>` or `X-Adaptor-Signature: HMAC-SHA256(...)`
- `Idempotency-Key: <run_id>`
- `X-Paperclip-Run-Id`, `X-Paperclip-Agent-Id`, `X-Paperclip-Company-Id`

**Body**

```json
{
  "run_id": "uuid",
  "company_id": "uuid",
  "agent_id": "uuid",
  "agent_name": "Hermes Engineer",
  "task_id": "uuid-or-null",
  "task_title": "Implement feature X",
  "task_body": "Acceptance criteria ...",
  "wake_reason": "issue_assigned",
  "workspace": {
    "cwd": "/var/workspaces/company/agent/repo",
    "env": { "CUSTOM": "value" }
  },
  "limits": {
    "timeout_sec": 300,
    "grace_sec": 10,
    "max_iterations": 50
  },
  "hermes": {
    "command": "hermes",
    "model": "anthropic/claude-sonnet-4",
    "persist_session": true,
    "skip_memory": false,
    "enabled_toolsets": ["terminal", "file", "web"],
    "context_files": ["/path/to/AGENTS.md"],
    "extra_args": [],
    "prompt_template": "..."
  },
  "paperclip_env": {
    "PAPERCLIP_API_URL": "https://paperclip.example.com",
    "PAPERCLIP_API_KEY": "jwt..."
  }
}
```

**Response 200**

```json
{
  "job_id": "uuid",
  "exit_code": 0,
  "timed_out": false,
  "summary": "Final assistant text or parsed summary",
  "session_id": "hermes-session-id",
  "usage": {
    "input_tokens": 0,
    "output_tokens": 0,
    "total_tokens": 0
  },
  "cost_usd": null,
  "result_json": {},
  "log_ref": "s3://bucket/logs/..."
}
```

#### `POST /v1/execute/async` (long runs)

- `202 Accepted` with `{ "job_id", "status": "queued" }`
- On completion: POST to Paperclip webhook or poll `GET /v1/jobs/{job_id}`.

#### `POST /v1/jobs/{job_id}/cancel`

SIGTERM → SIGKILL after `grace_sec`.

#### `GET /healthz` / `GET /readyz` / `GET /metrics`

Health, readiness (DB + disk + hermes binary), Prometheus metrics.

### 7.2 Execution sequence (heartbeat with session resume)

```mermaid
sequenceDiagram
  participant PC as Paperclip_HTTP_adapter
  participant OA as Super_org
  participant PE as Policy_engine
  participant MB as Memory_broker
  participant DB as Job_store
  participant HM as Hermes_CLI

  PC->>OA: POST /v1/execute Idempotency-Key=run_id
  OA->>DB: check idempotency
  alt duplicate
    OA-->>PC: 200 cached result
  else new
    OA->>DB: load employee + hermes_session_id
    OA->>PE: POST /policy/evaluate
    PE-->>OA: allow + resolved toolsets
    OA->>MB: POST /memory/context-packet
    MB-->>OA: ranked memory + published skills
    OA->>OA: build TaskPacket write context files set HERMES_HOME
    OA->>HM: spawn hermes chat -q with optional resume
    HM-->>OA: stdout stderr exit_code
    OA->>OA: parse usage session_id
    OA->>DB: persist result + session_id
    OA-->>PC: 200 JSON result
  end
```

### 7.3 Execution bridge layout (repository root)

The **execution bridge** is not a nested subfolder: it lives at the **super-org
repository root** (Python package `org_adaptor` under `src/org_adaptor/`) beside
sibling services.

```text
super-org/                         # repo root = adaptor project root
├── pyproject.toml                 # execution bridge (org_adaptor package)
├── Dockerfile                     # image for Paperclip-facing service
├── .env.example
├── migrations/                    # adaptor job store / employees SQL
└── src/org_adaptor/
    ├── main.py             # FastAPI app factory
    ├── config.py           # pydantic-settings
    ├── api/
    │   ├── routes/
    │   │   ├── health.py
    │   │   ├── execute.py
    │   │   └── jobs.py
    │   └── deps.py         # auth, rate limit
    ├── domain/
    │   ├── models.py       # TaskPacket, ExecuteRequest/Response
    │   ├── ids.py
    │   └── events.py
    ├── services/
    │   ├── job_service.py
    │   ├── hermes_runner.py
    │   ├── prompt_builder.py
    │   ├── usage_parser.py
    │   └── session_store.py
    ├── persistence/
    │   ├── base.py
    │   └── sqlite.py       # or postgres.py
    └── observability/
        ├── logging.py
        └── tracing.py
```

**Design choices**: FastAPI + uvicorn; SQLite for single-node, PostgreSQL for replicas; `asyncio.create_subprocess_exec` + bounded semaphore for concurrency; secrets never logged.

---

## 8. Policy engine

### 8.1 Policy types

| Policy | Inputs | Decision |
|--------|--------|----------|
| **Tool allowlist** | `role`, `tool_name` | `allow` / `deny` — enforced via `hermes.enabled_toolsets` before spawning |
| **Cost ceiling** | `agent_id`, `accumulated_cost`, `budget_limit` | `allow` / `pause_agent` |
| **Action classification** | `action_type` (from task metadata) | Class A/B/C → `auto` / `soft_approval` / `hard_approval` |
| **Scope validation** | `task_body`, `agent_role`, `workspace_path` | Reject if task scope mismatches role |
| **Prompt injection scan** | `task_body`, `context_files` content | Flag suspicious patterns |
| **Skill promotion gate** | `skill_id`, `eval_results` | `allow_promotion` / `block` |

### 8.2 Approval classes (requirements §7.1)

```yaml
approval_classes:
  A_autonomous:
    - read_code
    - draft_internal_notes
    - summarize_docs
    - prepare_plans
  B_soft_approval:
    - open_pr_draft
    - generate_customer_content
    - promote_skill_to_team
  C_hard_approval:
    - production_deploy
    - spend_money
    - send_external_message
    - delete_data
    - change_model_or_policy
    - publish_company_memory
```

### 8.3 Human override (requirements §7.2)

- `POST /v1/policy/override/pause-agent`
- `POST /v1/policy/override/revoke-skill`
- `POST /v1/policy/override/disable-tool`
- `POST /v1/policy/override/mark-memory-toxic`
- `POST /v1/policy/override/force-rerun`
- `POST /v1/policy/override/reassign-task`

### 8.4 API

| Endpoint | Purpose |
|----------|---------|
| `POST /v1/policy/evaluate` | Check an intended action against policies |
| `GET /v1/policy/roles/{role}` | Get policy profile for a role |
| `PUT /v1/policy/roles/{role}` | Update policy profile |
| `GET /v1/policy/audit?agent_id=...&since=...` | Audit log of policy decisions |

### 8.5 Integration with execution bridge

The execution bridge calls policy engine **before** spawning Hermes:

1. Validate task scope for this role.
2. Check budget ceiling.
3. Resolve tool allowlist → set `hermes.enabled_toolsets`.
4. Classify action → decide approval requirement.
5. If hard approval needed, return `202` to Paperclip with `approval_required` instead of executing.

---

## 9. Memory broker

### 9.1 Architecture

```mermaid
flowchart TB
  subgraph employees [Per_employee_Hermes_homes]
    H1[Agent_A_HERMES_HOME]
    H2[Agent_B_HERMES_HOME]
    H3[Agent_C_HERMES_HOME]
  end

  subgraph broker [Memory_broker]
    COLLECT[Collector]
    CLASSIFY[Classifier]
    DEDUP[Dedup_and_summarizer]
    EMBED[Embedding_service]
    APPROVE[Approval_gate]
    STORE[(Company_memory_DB)]
    RETRIEVE[Retrieval_API]
  end

  subgraph consumers [Downstream]
    INJECT[Context_injector]
    DASH[Dashboard_and_search]
  end

  H1 --> COLLECT
  H2 --> COLLECT
  H3 --> COLLECT
  COLLECT --> CLASSIFY
  CLASSIFY --> DEDUP
  DEDUP --> EMBED
  EMBED --> APPROVE
  APPROVE --> STORE
  STORE --> RETRIEVE
  RETRIEVE --> INJECT
  RETRIEVE --> DASH
  INJECT --> H1
  INJECT --> H2
  INJECT --> H3
```

### 9.2 Collection (how to read Hermes memory without forking Hermes)

The collector runs **after each execution-bridge job completes** (triggered by `hermes.job.completed` event) and reads:

| Source | Method | What to extract |
|--------|--------|-----------------|
| `MEMORY.md` | Parse file, split on `\n§\n` | Each entry = candidate memory item |
| `USER.md` | Parse file, split on `\n§\n` | User/company profile fragments |
| `state.db` | `SessionDB.export_session()` via Python or direct SQLite | Task summaries, tool call traces, final responses |
| `skills/` tree | Walk directory, read `SKILL.md`, parse YAML frontmatter | Candidate skills |

**Implementation**: after `hermes_runner` finishes a job:

1. Open `HERMES_HOME` for that agent.
2. Read `MEMORY.md`, diff against **last-known snapshot** in broker DB.
3. Extract **new entries** only.
4. Read `state.db` for the just-completed session messages.
5. Walk `skills/` for new/modified `SKILL.md` files (compare content hash against last snapshot).

### 9.3 Classification

Each extracted item gets classified:

```text
MemoryCandidate:
  id: uuid
  source_agent_id: str
  source_company_id: str
  source_task_id: str | null
  source_run_id: str
  content: str
  content_hash: sha256
  extracted_from: "memory_md" | "user_md" | "session_export" | "skill"
  timestamp: datetime

  # Classification fields
  scope: "private" | "team" | "company"
  memory_type: "fact" | "procedure" | "preference" | "decision" | "skill"
  sensitivity: "public" | "internal" | "confidential"
  team_tag: str | null
  quality_score: float | null
  approval_state: "draft" | "evaluated" | "approved" | "published" | "rejected"
```

**Classification rules** (configurable per company):

| Rule | Default |
|------|---------|
| Contains API keys, passwords, PII → `confidential` | Auto-detect via regex + optional LLM check |
| References internal architecture decisions → `internal` | Keyword match |
| General reusable knowledge → `public` | Default |
| Created by agent for own use → `private` scope | Default for `memory_md` entries |
| References team-specific patterns → `team` scope | Match against role→team mapping |
| Procedural "how to" → `procedure` type | Keyword + structure |
| Skill file → `skill` type | By source |

### 9.4 Deduplication and summarization

1. **Content hash** dedup: exact duplicates dropped.
2. **Semantic near-duplicate**: cosine similarity > 0.92 → merge (keep newer, link superseded).
3. **Summarize long items**: if content > 2000 chars, generate short summary via auxiliary LLM.

### 9.5 Storage schema (PostgreSQL + pgvector)

```sql
CREATE TABLE memory_items (
  id            UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  company_id    UUID NOT NULL,
  source_agent  UUID NOT NULL,
  source_task   UUID,
  source_run    UUID,
  content       TEXT NOT NULL,
  summary       TEXT,
  content_hash  TEXT NOT NULL,
  scope         TEXT NOT NULL CHECK (scope IN ('private','team','company')),
  memory_type   TEXT NOT NULL,
  sensitivity   TEXT NOT NULL DEFAULT 'internal',
  team_tag      TEXT,
  tags          TEXT[],
  embedding     vector(1536),
  quality_score FLOAT,
  approval_state TEXT NOT NULL DEFAULT 'draft',
  superseded_by UUID REFERENCES memory_items(id),
  created_at    TIMESTAMPTZ DEFAULT now(),
  updated_at    TIMESTAMPTZ DEFAULT now()
);

CREATE INDEX idx_memory_scope ON memory_items(company_id, scope, approval_state);
CREATE INDEX idx_memory_fts ON memory_items USING gin(to_tsvector('english', content));
CREATE INDEX idx_memory_embedding ON memory_items USING ivfflat(embedding vector_cosine_ops);

CREATE TABLE skill_assets (
  id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  company_id      UUID NOT NULL,
  name            TEXT NOT NULL,
  category        TEXT,
  owner_agent     UUID NOT NULL,
  version         TEXT DEFAULT '1.0.0',
  content         TEXT NOT NULL,
  content_hash    TEXT NOT NULL,
  description     TEXT,
  tags            TEXT[],
  publication_state TEXT NOT NULL DEFAULT 'draft',
  eval_pass_count INT DEFAULT 0,
  eval_fail_count INT DEFAULT 0,
  created_at      TIMESTAMPTZ DEFAULT now(),
  updated_at      TIMESTAMPTZ DEFAULT now(),
  UNIQUE(company_id, name, version)
);

CREATE TABLE evaluation_records (
  id          UUID PRIMARY KEY DEFAULT gen_random_uuid(),
  company_id  UUID NOT NULL,
  target_type TEXT NOT NULL,     -- 'task_run', 'skill', 'memory_item'
  target_id   UUID NOT NULL,
  criteria    JSONB,
  scores      JSONB,
  decision    TEXT NOT NULL,     -- 'pass', 'fail', 'needs_review'
  reviewer    TEXT NOT NULL,     -- 'auto', 'human', 'llm'
  notes       TEXT,
  created_at  TIMESTAMPTZ DEFAULT now()
);
```

### 9.6 Retrieval API

| Endpoint | Purpose |
|----------|---------|
| `GET /v1/memory/search?q=...&company_id=...&scope=...&limit=...` | Semantic + FTS hybrid search |
| `GET /v1/memory/{id}` | Single item |
| `POST /v1/memory/context-packet` | Build ranked context for a specific agent + task within a token budget |
| `GET /v1/skills/catalog?company_id=...&state=published` | Published skill catalog |
| `GET /v1/skills/{id}` | Single skill content |

### 9.7 Context injection (pre-run — no Hermes changes)

Before the execution bridge spawns Hermes:

1. Call `POST /v1/memory/context-packet` with `{ company_id, agent_id, task_id, task_body, role, max_tokens }`.
2. Broker returns **ranked memory snippets** and **relevant published skills** within token budget.
3. Execution bridge writes this to a **temporary context file** under the agent's workspace.
4. Pass that file path in `hermes.context_files` so Hermes loads it as project context.

Company memory flows into Hermes as **read-only context files**.

### 9.8 Skill distribution (post-promotion — no Hermes changes)

When a skill reaches `published` state:

1. Broker writes `SKILL.md` to every eligible agent's `$HERMES_HOME/skills/company-shared/<name>/SKILL.md`.
2. Next Hermes run sees it in the skill index (system prompt scans `skills/` at startup).
3. Track distribution in broker DB to avoid re-writing unchanged skills.

File-copy distribution — no Hermes API needed.

---

## 10. Evaluation engine

### 10.1 Task success evaluation (§8.1)

For each completed job, the execution bridge posts:

```json
{
  "run_id": "uuid",
  "agent_id": "uuid",
  "task_id": "uuid",
  "acceptance_criteria": "...",
  "agent_summary": "...",
  "exit_code": 0,
  "usage": { "input_tokens": 0, "output_tokens": 0 },
  "cost_usd": 0.0,
  "duration_sec": 120,
  "retries": 0,
  "policy_incidents": []
}
```

| Criterion | Method |
|-----------|--------|
| Acceptance criteria met | LLM judge: compare criteria vs summary + artifacts |
| Quality score (0–1) | LLM rubric or heuristic (code compiles, tests pass) |
| Latency | Compare `duration_sec` against historical median |
| Cost efficiency | `cost_usd` vs budget cap and baseline |
| Policy incidents | Count from policy engine audit log |
| Human correction needed | Flag if task was reassigned or rerun with override |

### 10.2 Skill evaluation (§8.2)

Before promotion from `evaluated` → `approved`:

1. **Benchmark test**: Run skill against synthetic test scenarios.
2. **No-skill baseline**: Compare quality with and without the skill.
3. **Safety scan**: Check for hallucinated steps, secrets, unsafe commands.
4. **Regression check**: If replacing previous version, ensure no quality drop.

### 10.3 Memory quality evaluation (§8.3)

| Check | Method |
|-------|--------|
| Factuality | Cross-reference with source task artifacts |
| Scope correctness | Validate scope tag matches content |
| Duplication | Embedding similarity (threshold 0.92) |
| Sensitivity | Regex + LLM scan for secrets/PII |
| Usefulness | Track retrieval count in subsequent tasks |
| Freshness | Flag items older than configurable TTL |

### 10.4 API

| Endpoint | Purpose |
|----------|---------|
| `POST /v1/eval/task` | Evaluate a completed task run |
| `POST /v1/eval/skill` | Evaluate a candidate skill |
| `POST /v1/eval/memory` | Evaluate a memory item |
| `GET /v1/eval/history?agent_id=...&type=...` | Evaluation history |
| `GET /v1/eval/metrics?company_id=...` | Aggregated scores for dashboards |

---

## 11. Event bus

### 11.1 Event catalog

| Event | Producer | Consumers |
|-------|----------|-----------|
| `paperclip.task.assigned` | Execution bridge | Job dispatcher |
| `paperclip.task.updated` | Execution bridge | Dashboard |
| `paperclip.approval.required` | Policy engine | Paperclip UI / notifications |
| `paperclip.approval.resolved` | Execution bridge | Job dispatcher |
| `hermes.job.queued` | Job dispatcher | Metrics |
| `hermes.job.started` | Hermes runner | Metrics, dashboard |
| `hermes.job.completed` | Hermes runner | Eval engine, memory collector, metrics |
| `hermes.job.failed` | Hermes runner | Alerting, metrics |
| `memory.item.collected` | Memory collector | Classifier |
| `memory.item.classified` | Classifier | Eval engine |
| `memory.item.ingested` | Memory broker | Dashboard |
| `memory.item.rejected` | Eval engine | Audit log |
| `skill.candidate.created` | Memory collector | Skill evaluator |
| `skill.evaluated` | Eval engine | Approval gate |
| `skill.promoted` | Memory broker | Skill distributor |
| `skill.distributed` | Skill distributor | Audit log |
| `policy.violation.detected` | Policy engine | Alerting, audit log |

### 11.2 Event envelope

```json
{
  "event_id": "uuid",
  "event_type": "hermes.job.completed",
  "timestamp": "ISO8601",
  "company_id": "uuid",
  "agent_id": "uuid",
  "correlation_id": "run_id or task_id",
  "payload": { }
}
```

### 11.3 Implementation

Redis Streams for production; in-memory for dev/testing.

---

## 12. End-to-end task lifecycle

Requirements §3.4.1 steps 1–13:

```mermaid
sequenceDiagram
  participant PC as Paperclip
  participant OA as Super_org
  participant PE as Policy_engine
  participant HM as Hermes
  participant MB as Memory_broker
  participant EV as Evaluation_engine
  participant EB as Event_bus

  PC->>OA: heartbeat or task assignment
  OA->>EB: paperclip.task.assigned
  OA->>PE: POST /policy/evaluate
  alt denied or needs approval
    PE-->>OA: deny or escalate
    OA->>EB: paperclip.approval.required
    OA-->>PC: 202 approval_required
  else allowed
    OA->>MB: POST /memory/context-packet
    MB-->>OA: ranked memories and published skills
    OA->>OA: build TaskPacket + write context files
    OA->>EB: hermes.job.started
    OA->>HM: spawn hermes chat -q
    HM-->>OA: result stdout stderr usage
    OA->>EB: hermes.job.completed
    OA-->>PC: 200 result
    OA->>EV: POST /eval/task
    EV->>EB: eval result
    OA->>MB: POST collect new memories and skills
    MB->>MB: classify deduplicate embed
    MB->>EV: POST /eval/memory and /eval/skill
    alt promotion approved
      MB->>MB: promote to published
      MB->>EB: skill.promoted
      MB->>OA: distribute skill files to agents
    end
  end
```

---

## 13. Memory sharing: complete flow

```mermaid
flowchart TB
  subgraph run_phase [During_Hermes_run]
    HM[Hermes_agent]
    HM -->|writes| MEM[MEMORY.md]
    HM -->|writes| SKILL[skills/SKILL.md]
    HM -->|stores| SDB[state.db_sessions]
  end

  subgraph collect_phase [Post_run_collection]
    COLLECT[Collector] -->|reads| MEM
    COLLECT -->|reads| SKILL
    COLLECT -->|reads| SDB
    COLLECT -->|diffs vs snapshot| DELTA[New_entries_and_skills]
  end

  subgraph process_phase [Processing]
    DELTA --> CLASS[Classifier]
    CLASS -->|scope_type_sensitivity| DEDUP[Dedup]
    DEDUP --> EMBED_SVC[Embedder]
    EMBED_SVC --> EVAL_MEM[Memory_evaluator]
    EVAL_MEM -->|pass| APPROVE[Approval_gate]
    EVAL_MEM -->|fail| REJECT[Rejected_log]
  end

  subgraph store_phase [Storage]
    APPROVE -->|approved| PGVEC[(Postgres_pgvector)]
  end

  subgraph distribute_phase [Distribution]
    PGVEC --> CTX[Context_packet_builder]
    PGVEC --> SKILL_DIST[Skill_distributor]
    CTX -->|pre_run_context_file| NEXT_AGENT[Next_Hermes_run]
    SKILL_DIST -->|copy_SKILL.md| AGENT_HOMES[Other_agents_HERMES_HOME]
  end
```

**Step-by-step**:

1. **Hermes runs** as usual, writes to `MEMORY.md`, `skills/`, `state.db` under its own `HERMES_HOME`.
2. **Collector** (triggered by `hermes.job.completed` event) reads the agent's `HERMES_HOME`, diffs against last-known snapshot.
3. **New entries** are extracted, classified (scope, type, sensitivity), deduplicated, embedded.
4. **Evaluation engine** scores quality, checks for secrets/PII, validates factuality.
5. **Approval gate** decides: `approved` items enter the shared DB; `rejected` items are logged.
6. **Before next run**, the execution bridge calls memory broker for a **context packet** (ranked relevant memories) and writes it as a **temp context file** that Hermes loads.
7. **Published skills** are physically copied as `SKILL.md` into target agents' `HERMES_HOME/skills/company-shared/` directories so they appear in the skill index automatically.

No Hermes code change is required at any point.

---

## 14. Reverse path: Hermes → Paperclip

Hermes uses `PAPERCLIP_API_URL` and `PAPERCLIP_API_KEY` from the environment the execution bridge sets. Board API traffic goes **directly** Paperclip ↔ Hermes, not through the execution bridge.

- Set these only when the operator opts in and secrets are injected securely (vault sidecar).
- If all egress must be audited, add an optional HTTP proxy in front of Paperclip API for agent traffic.

---

## 15. Monorepo layout

```text
super-org/                                # repo root = execution bridge (Compose service `super-org`)
├── .gitmodules
├── .env.example
├── pyproject.toml                        # execution bridge package
├── Dockerfile
├── bootstrap.sh
├── docker-compose.yml
├── docker-compose.dev.yml
├── migrations/                         # adaptor SQL migrations
│
├── paperclip/                            # git submodule (pinned tag)
├── hermes-agent/                         # git submodule (pinned tag)
│
├── src/org_adaptor/                      # FastAPI app (Paperclip → Hermes)
│
├── memory-broker/                        # Python — shared knowledge
│   ├── pyproject.toml
│   ├── Dockerfile
│   ├── .env.example
│   └── src/memory_broker/
│       ├── main.py
│       ├── api/routes/
│       │   ├── search.py
│       │   ├── ingest.py
│       │   ├── skills.py
│       │   └── context_packet.py
│       └── services/
│           ├── collector.py
│           ├── classifier.py
│           ├── dedup.py
│           ├── embedder.py
│           ├── skill_distributor.py
│           └── approval_gate.py
│
├── policy-engine/                        # Python — governance
│   ├── pyproject.toml
│   ├── Dockerfile
│   ├── .env.example
│   └── src/policy_engine/
│       ├── main.py
│       └── services/
│           ├── tool_policy.py
│           ├── budget_policy.py
│           ├── action_classifier.py
│           ├── scope_validator.py
│           └── injection_scanner.py
│
├── eval-engine/                          # Python — quality gates
│   ├── pyproject.toml
│   ├── Dockerfile
│   ├── .env.example
│   └── src/eval_engine/
│       ├── main.py
│       └── services/
│           ├── task_evaluator.py
│           ├── skill_evaluator.py
│           ├── memory_evaluator.py
│           └── llm_judge.py
│
├── shared/                               # shared Python types
│   ├── pyproject.toml
│   └── src/shared/
│       ├── events.py
│       ├── task_packet.py
│       ├── role_templates.py
│       └── constants.py
│
├── infrastructure/
│   ├── docker/
│   ├── kubernetes/
│   │   ├── base/
│   │   ├── overlays/dev/
│   │   └── overlays/prod/
│   ├── scripts/
│   │   ├── bootstrap.sh
│   │   ├── backup.sh
│   │   └── restore.sh
│   └── terraform/
│
├── config/
│   ├── roles.yaml
│   ├── policies.yaml
│   └── company-defaults.yaml
│
├── docs/
│   ├── requirements.md
│   ├── paperclip-hermes-integration.md
│   ├── system-architecture.md            # this document
│   ├── adr/
│   │   └── 001-cli-over-acp.md
│   └── guides/
│       ├── local-setup.md
│       ├── deployment.md
│       ├── secrets.md
│       ├── role-templates.md
│       ├── task-lifecycle.md
│       ├── memory-model.md
│       ├── governance.md
│       ├── troubleshooting.md
│       └── upgrade-dependencies.md
│
└── tests/
    ├── unit/
    ├── contract/
    ├── integration/
    └── e2e/
```

---

## 16. Deployment

### 16.1 Docker Compose (MVP / single VM)

```yaml
services:
  paperclip:
    build: ./paperclip
    ports: ["3100:3100"]
    environment:
      DATABASE_URL: postgres://paperclip:pw@postgres:5432/paperclip
    depends_on: [postgres]

  super-org:
    build:
      context: .
      dockerfile: Dockerfile
    ports: ["8080:8080"]
    environment:
      DATA_DIR: /data
      MEMORY_BROKER_URL: http://memory-broker:8081
      POLICY_ENGINE_URL: http://policy-engine:8082
      EVAL_ENGINE_URL: http://eval-engine:8083
      EVENT_BUS_REDIS_URL: redis://redis:6379/0
    volumes:
      - super-org-data:/data
      - workspaces:/var/workspaces
    depends_on: [postgres, redis]

  memory-broker:
    build: ./memory-broker
    ports: ["8081:8081"]
    environment:
      DATABASE_URL: postgres://memory:pw@postgres:5432/memory
      EMBEDDING_PROVIDER: openai
    depends_on: [postgres]

  policy-engine:
    build: ./policy-engine
    ports: ["8082:8082"]
    environment:
      DATABASE_URL: postgres://policy:pw@postgres:5432/policy
    depends_on: [postgres]

  eval-engine:
    build: ./eval-engine
    ports: ["8083:8083"]
    environment:
      DATABASE_URL: postgres://eval:pw@postgres:5432/eval
      LLM_JUDGE_MODEL: anthropic/claude-sonnet-4
    depends_on: [postgres]

  postgres:
    image: pgvector/pgvector:pg17
    volumes: [pg-data:/var/lib/postgresql/data]
    environment:
      POSTGRES_PASSWORD: pw

  redis:
    image: redis:7-alpine
    volumes: [redis-data:/data]

volumes:
  super-org-data:
  workspaces:
  pg-data:
  redis-data:
```

### 16.2 Kubernetes (production)

- 2+ replicas of the execution bridge (repo-root service) / memory-broker / policy-engine / eval-engine only if PostgreSQL backs shared state.
- Size nodes for peak concurrent `hermes` children (bursty CPU/RAM).
- Non-root, `readOnlyRootFilesystem`, TLS at ingress, mTLS or API key between services.
- Liveness/readiness probes per service; readiness fails if disk > 90% full.

### 16.3 Split topology (Paperclip remote + workers local)

- Paperclip in region A; execution bridge (`super-org` deployment) + Hermes in region B near data/repos.
- Paperclip HTTP adapter calls public adaptor URL; strict auth + IP allowlist.
- `workspace.cwd` must exist **on the worker host** (git sync sidecar, NFS, or object-store checkout).

---

## 17. Failure modes

| Scenario | Behavior |
|----------|----------|
| Hermes OOM | Execution bridge marks job failed; `exit_code` null; surface error to Paperclip run |
| Idempotent retry | Same `run_id` returns cached result without double-spawn |
| Session lost | If Hermes DB wiped, execution bridge drops stale `hermes_session_id` and starts fresh |
| Execution bridge crash mid-run | Job stuck "running"; lease/timeout in DB + reconciler marks stale after `timeout_sec` |
| Memory broker down | Execution bridge skips context packet; Hermes runs with local memory only (degraded) |
| Policy engine down | Execution bridge fails open or closed per config; default: fail closed (reject task) |
| Eval engine down | Results stored; evaluation deferred to next poll cycle |

---

## 18. Paperclip configuration (no code changes)

1. Create agent with `adapterType: http`.
2. Set adapter URL to `https://<execution-bridge-host>/v1/execute` (on Compose: `http://super-org:8080/v1/execute` from other containers).
3. Configure auth headers and `timeoutSec` consistent with execution bridge + ingress.
4. Ensure workspace paths exist **on the host running the `super-org` service**.

---

## 19. Future: ACP backend

The execution bridge can add a `HermesACPBackend` (stdio JSON-RPC client) while keeping the REST contract to Paperclip unchanged. Benefits: structured usage, graceful cancel, permission callbacks, streaming. Prefer CLI backend initially for simplicity.

---

## 20. Requirements coverage matrix

| Requirement section | Covered by |
|---------------------|------------|
| §2.1 Orchestration | Paperclip (unchanged) |
| §2.2 Agent runtime | Hermes (unchanged) + execution bridge runner |
| §2.3 Self-improvement | Hermes local skills + memory broker promotion pipeline |
| §3.1 Repo structure | Monorepo layout (§15) |
| §3.2 Deployment | Docker Compose + Kubernetes (§16) |
| §3.3.1 Orchestration adapter | Execution bridge (§7) |
| §3.3.2 Agent runner | Execution bridge `hermes_runner` (§7) |
| §3.3.3 Memory broker | Memory broker service (§9) |
| §3.3.4 Policy engine | Policy engine service (§8) |
| §3.3.5 Evaluation engine | Eval engine service (§10) |
| §3.4 Task lifecycle | End-to-end sequence (§12) |
| §3.5 Role model | Role templates + employee registry (§5) |
| §3.6 Memory requirements | Hermes local (§3) + broker shared (§9) |
| §3.7 Tooling/permissions | Policy engine tool allowlists (§8) |
| §4.1 Internal APIs | Distributed REST across services |
| §4.2 Event bus | Event bus (§11) |
| §5.1 Data model | Broker DB (§9.5), employee registry (§5.2), eval records (§9.5) |
| §6 Non-functional | Structured logs, trace IDs, metrics per service |
| §7 Governance | Policy engine (§8) + approval classes + human override |
| §8 Evaluation | Eval engine (§10) |
| §9 Testing | Monorepo `tests/` tree (§15) |
| §10 Documentation | `docs/` tree in monorepo (§15) |
| §11 MVP | All four services + docker-compose |
