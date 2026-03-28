# Execution bridge: HTTP contract (Paperclip → `super-org` service)

**Version**: 0.1 (planning)  
**Base path**: `/v1`

## Authentication

- `Authorization: Bearer <adaptor_api_key>` **or**
- `X-Adaptor-Signature: HMAC-SHA256(...)` over canonical request body (exact signing
  rules TBD in implementation; MUST be documented in secrets guide).

## Correlation headers (required on execute)

- `Idempotency-Key`: Paperclip `run_id` (duplicate POST returns cached terminal
  result)
- `X-Paperclip-Run-Id`
- `X-Paperclip-Agent-Id`
- `X-Paperclip-Company-Id`

## POST `/execute`

Synchronous execution for bounded runs.

### Request body (JSON)

| Field | Type | Required | Notes |
|-------|------|----------|-------|
| run_id | UUID | yes | |
| company_id | UUID | yes | |
| agent_id | UUID | yes | |
| agent_name | string | yes | Display |
| task_id | UUID \| null | yes | Null for idle heartbeat |
| task_title | string | yes | May be empty string |
| task_body | string | yes | Acceptance criteria text |
| wake_reason | string | yes | e.g. `issue_assigned` |
| workspace | object | yes | `cwd` (absolute path on worker host), `env` map |
| limits | object | yes | `timeout_sec`, `grace_sec`, `max_iterations` |
| hermes | object | yes | See below |
| paperclip_env | object | yes | Passthrough env vars for Hermes (API URL, keys) |

**hermes object**

| Field | Type | Notes |
|-------|------|-------|
| command | string | Default `hermes` |
| model | string | |
| persist_session | boolean | |
| skip_memory | boolean | |
| enabled_toolsets | string[] | After policy merge |
| context_files | string[] | Absolute paths |
| extra_args | string[] | |
| prompt_template | string | Rendered with task fields |

### Response 200

| Field | Type | Notes |
|-------|------|-------|
| job_id | UUID | |
| exit_code | int \| null | |
| timed_out | boolean | |
| summary | string | Final assistant text or parsed summary |
| session_id | string | Hermes session for persistence |
| usage | object | `input_tokens`, `output_tokens`, `total_tokens` |
| cost_usd | number \| null | |
| result_json | object | Extensible artifact refs |
| log_ref | string \| null | Optional object-store pointer |
| degraded | object \| null | e.g. `{ "memory_broker": "unavailable" }` — MUST be set when degradation occurred |

### Response 202 (approval required)

Body MUST include `approval_required: true`, stable `job_id` or `approval_id`, and
reason codes aligned with policy engine vocabulary. No Hermes spawn.

### Errors

- **4xx**: Structured JSON `{ "error": { "code", "message", "detail" } }` — codes
  stable for orchestration (e.g. `policy_denied`, `budget_exceeded`, `paused_agent`,
  `workspace_missing`, `invalid_scope`).
- **5xx**: Same envelope; no silent empty body.

## POST `/execute/async`

- Returns **202** `{ "job_id", "status": "queued" }`.
- Completion: webhook callback URL (if provided in request extension) or poll
  `GET /jobs/{job_id}`.

## GET `/jobs/{job_id}`

Returns job status and, if terminal, same result fields as synchronous `200`.

## POST `/jobs/{job_id}/cancel`

SIGTERM → SIGKILL after `grace_sec` from active job record.

## GET `/healthz`, `/readyz`, `/metrics`

Standard liveness, readiness (DB + disk + `hermes` binary on PATH), Prometheus
metrics.
