# Data Model: Super-Org AI Company Platform

**Feature**: `001-platform-integration-spec`  
**Spec**: [spec.md](./spec.md)

## Entity relationship (logical)

```text
Company 1──* Employee
Company 1──* MemoryItem
Company 1──* SkillAsset
Company 1──* EvaluationRecord

Employee 1──* TaskBinding (via orchestration task reference)
Employee *──* MemoryItem (source / permissions for read)

SkillAsset ─── EvaluationRecord (target)
MemoryItem ─── EvaluationRecord (target)
Job / TaskBinding ─── EvaluationRecord (task_run)
```

## Company

| Field | Type | Notes |
|-------|------|-------|
| id | UUID | Primary key |
| name | text | Display |
| orchestration_ref | text/UUID | External company id from control plane |
| policy_profile_id | UUID | FK to policy profile or config key |
| created_at | timestamptz | |

## Employee (registry)

Stable mapping from orchestration agent to runtime home and session (architecture §5.2).

| Field | Type | Notes |
|-------|------|-------|
| id | UUID | Internal employee row |
| company_id | UUID | NOT NULL, FK |
| paperclip_agent_id | UUID | NOT NULL, UNIQUE per company |
| role | text | `ceo`, `cto`, `engineer`, `marketer`, `researcher`, … |
| display_name | text | |
| hermes_home | text | Absolute path under DATA_DIR |
| hermes_session_id | text | Nullable; cleared if Hermes store lost |
| model | text | Resolved model id |
| tool_policy_set | text | Reference to policy bundle version |
| memory_scope | text | Serialized scope config or version key |
| status | text | `active`, `paused`, `terminated` |
| created_at / updated_at | timestamptz | |

**Constraints**: `UNIQUE(company_id, paperclip_agent_id)`

## Task binding / job store (execution bridge at repository root)

| Field | Type | Notes |
|-------|------|-------|
| job_id | UUID | UUIDv7 recommended (architecture) |
| company_id | UUID | |
| agent_id | UUID | paperclip agent |
| run_id | UUID | Idempotency / Paperclip correlation |
| task_id | UUID | Nullable for idle heartbeats |
| state | text | `queued`, `running`, `completed`, `failed`, `cancelled`, `approval_pending` |
| idempotency_key | text | Usually `run_id` |
| task_packet_json | jsonb | Snapshot of canonical work packet |
| result_json | jsonb | Terminal result for cache replay |
| workspace_path | text | Validated before run |
| started_at / finished_at | timestamptz | |
| timeout_sec / grace_sec | int | From request |

**Rules**:

- **Idempotency**: Same `idempotency_key` + `company_id` returns stored terminal
  `result_json` without re-spawn.
- **Stale running**: Reconciler marks `failed` or `timed_out` after `timeout_sec +
  grace` if process lost.

## Memory item (memory broker)

Aligned with architecture §9.5; stores classified, searchable knowledge.

| Field | Type | Notes |
|-------|------|-------|
| id | UUID | |
| company_id | UUID | |
| source_agent | UUID | |
| source_task | UUID | Nullable |
| source_run | UUID | Nullable |
| content | text | NOT NULL |
| summary | text | Optional LLM summary |
| content_hash | text | NOT NULL, dedup |
| scope | text | `private`, `team`, `company` |
| memory_type | text | `fact`, `procedure`, `preference`, `decision`, `skill`, … |
| sensitivity | text | `public`, `internal`, `confidential` |
| team_tag | text | Nullable |
| tags | text[] | |
| embedding | vector(1536) | Dimension fixed per embedding provider |
| quality_score | float | Nullable until evaluated |
| approval_state | text | `draft`, `evaluated`, `approved`, `published`, `rejected` |
| superseded_by | UUID | Self-FK |
| created_at / updated_at | timestamptz | |

**Indexes**: `(company_id, scope, approval_state)`, GIN FTS on `content`, ivfflat on
`embedding` (tune lists at scale).

## Skill asset

| Field | Type | Notes |
|-------|------|-------|
| id | UUID | |
| company_id | UUID | |
| name | text | |
| category | text | Nullable |
| owner_agent | UUID | |
| version | text | Default `1.0.0` |
| content | text | Full SKILL.md body |
| content_hash | text | |
| description | text | |
| tags | text[] | |
| publication_state | text | `draft`, `evaluated`, `approved`, `published`, `deprecated`, `archived` |
| eval_pass_count / eval_fail_count | int | |
| created_at / updated_at | timestamptz | |

**Constraints**: `UNIQUE(company_id, name, version)`

## Evaluation record

| Field | Type | Notes |
|-------|------|-------|
| id | UUID | |
| company_id | UUID | |
| target_type | text | `task_run`, `skill`, `memory_item` |
| target_id | UUID | job_id or asset id |
| criteria | jsonb | Rubric inputs |
| scores | jsonb | Numeric / structured |
| decision | text | `pass`, `fail`, `needs_review` |
| reviewer | text | `auto`, `human`, `llm` |
| notes | text | |
| created_at | timestamptz | |

## Policy audit / override events

Immutable append-only style (implementation may use table + WORM or event stream).

| Field | Type | Notes |
|-------|------|-------|
| id | UUID | |
| company_id | UUID | |
| actor | text | `system`, operator id, `api` |
| event_type | text | `policy_decision`, `override_pause`, `override_revoke_skill`, … |
| agent_id | UUID | Nullable |
| payload | jsonb | Decision inputs/outputs |
| created_at | timestamptz | |

## Hermes home snapshot (broker collector)

Optional table for diff-based ingestion (architecture §9.2):

| Field | Type | Notes |
|-------|------|-------|
| employee_id | UUID | FK |
| memory_md_hash | text | Last seen hash of MEMORY.md |
| user_md_hash | text | |
| skills_manifest_hash | text | Or per-file map in jsonb |
| updated_at | timestamptz | |

## State transitions

### Job state

`queued` → `running` → (`completed` | `failed` | `cancelled`)  
`queued` → `approval_pending` (policy) → `queued` | `rejected`

### Memory approval_state

`draft` → `evaluated` → (`approved` → `published`) | `rejected`

### Skill publication_state

`draft` → `evaluated` → `approved` → `published` → `deprecated` → `archived`

## Validation rules (from spec)

- **Scope vs sensitivity**: Confidential items MUST NOT enter company retrieval until
  explicit approval (spec US4).
- **Content hash**: Required on all ingested memory and skills for dedup and
  idempotent distribution.
- **Employee isolation**: `hermes_home` MUST be unique per `(company_id,
  paperclip_agent_id)` and path MUST NOT overlap another employee’s prefix.
