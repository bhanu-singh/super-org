# Step-by-step: testing Phase 3 / User Story 1 (US1)

This guide walks through **what US1 covers**, how to configure **Hermes**, **Paperclip**, and the **execution bridge** (`super-org`), and how to verify behavior manually and with automated tests.

**US1 scope (today):**

- `POST /v1/execute` — synchronous run, idempotency, Hermes subprocess, structured success/failure
- `POST /v1/execute/async` — **202** queue stub (no worker yet)
- `GET /v1/jobs/{job_id}` and `POST /v1/jobs/{job_id}/cancel`
- Optional **`ADAPTOR_API_KEY`** — when set, Paperclip must send `Authorization: Bearer <key>`
- Hermes stdout must end with a **telemetry line** (see §5) for successful parsing after a real run

**References:** [HTTP contract](../../specs/001-platform-integration-spec/contracts/org-adaptor-execute.md), [Paperclip ↔ Hermes](../paperclip-hermes-integration.md), [quickstart](../../specs/001-platform-integration-spec/quickstart.md).

---

## 1. Prerequisites

| Item | Notes |
|------|--------|
| Python | 3.12+ (matches `pyproject.toml`) |
| Git + submodules | `hermes-agent/` and optionally `paperclip/` |
| Docker (optional) | For full Compose stack; not required for local Python + SQLite tests |
| Network | Paperclip must reach the execution bridge URL; bridge must reach model/API endpoints Hermes uses |

---

## 2. Clone and submodules

```bash
git clone <your-fork-or-upstream-url> super-org
cd super-org
git submodule update --init --recursive
```

Pin versions per [docs/submodules.md](../submodules.md) for reproducible runs.

---

## 3. Execution bridge environment (`.env`)

Copy the template and edit **secrets** (never commit real keys):

```bash
cp .env.example .env
```

### 3.1 Variable reference

| Variable | Required | Purpose |
|----------|----------|---------|
| `DATA_DIR` | Yes | On disk: Hermes homes, local state. In Compose often `/data` (volume). |
| `DATABASE_URL` | Yes | Job store. Examples: `sqlite+aiosqlite:////absolute/path/jobs.sqlite` (local file) or `postgresql://user:pass@host:5432/dbname` (Compose/Postgres). |
| `REDIS_URL` | Yes | Reserved for later phases; must be set for app settings to load. |
| `EVENT_BUS_REDIS_URL` | Yes | Same as above for US1; used by later event publishing. |
| `MEMORY_BROKER_URL` | Yes | URL of memory-broker service (not called in US1 execute path). |
| `POLICY_ENGINE_URL` | Yes | URL of policy engine (US1 uses a **policy stub**; no HTTP call yet). |
| `EVAL_ENGINE_URL` | Yes | URL of eval engine (unused in US1 execute path). |
| `ADAPTOR_API_KEY` | Optional | If **set to a non-empty string**, every `/v1/execute`, `/v1/execute/async`, and `/v1/jobs/*` request must send `Authorization: Bearer <same value>`. If **unset** or empty, auth is **disabled** (dev only). |
| `HERMES_COMMAND` | Informational | US1 reads Hermes **command from the JSON body** (`hermes.command`, default `hermes`). You can document your standard binary name here; the running app uses the request body. |

### 3.2 Local dev example (SQLite, no Docker)

Use **absolute** paths in `DATABASE_URL` for SQLite:

```bash
# .env fragment — adjust paths
DATA_DIR=/tmp/super-org-data
DATABASE_URL=sqlite+aiosqlite:////tmp/super-org-data/jobs.sqlite
REDIS_URL=redis://127.0.0.1:6379/0
EVENT_BUS_REDIS_URL=redis://127.0.0.1:6379/1
MEMORY_BROKER_URL=http://127.0.0.1:8081
POLICY_ENGINE_URL=http://127.0.0.1:8082
EVAL_ENGINE_URL=http://127.0.0.1:8083
# Leave empty for no auth, or set for Paperclip integration:
# ADAPTOR_API_KEY=
```

Create `DATA_DIR` and ensure the SQLite file path is writable.

### 3.3 Docker Compose example

Compose injects env via `docker-compose.yml`. Align `DATABASE_URL` with a database that **exists** on your Postgres instance. The sample Compose file uses **one** Postgres cluster with multiple logical DB names; you may need an **init script** (see [infrastructure/docker/README.md](../../infrastructure/docker/README.md) — “PostgreSQL (MVP caveat)”) before all services connect cleanly.

For **super-org only**, point `DATABASE_URL` at a database and role you have created, or use SQLite inside the container by overriding env (advanced).

### 3.4 API key behavior (Paperclip ↔ bridge)

- **Contract:** `Authorization: Bearer <adaptor_api_key>` ([org-adaptor-execute.md](../../specs/001-platform-integration-spec/contracts/org-adaptor-execute.md)).
- **Implementation:** only **Bearer** is implemented today; `X-Adaptor-Signature` (HMAC) is not wired yet.
- **Paperclip:** configure your HTTP adapter (or reverse proxy) to add:
  - `Authorization: Bearer <same secret as ADAPTOR_API_KEY>`
- Store the secret in Paperclip’s **secrets / environment / vault**, not in task bodies.

---

## 4. Install Hermes (employee runtime)

Hermes lives in the **`hermes-agent/`** submodule (see [NousResearch/hermes-agent](https://github.com/NousResearch/hermes-agent)). Build/install steps follow **upstream docs** (Node/pnpm or release binary, depending on tag).

### 4.1 Goal for US1

The execution bridge runs, on the **host or in the container** where `super-org` runs:

```text
<hermes.command> chat -q …
```

with:

- **`cwd`** = `workspace.cwd` from the JSON body (must exist on that machine).
- **Environment** = process environment merged with `workspace.env` then `paperclip_env` (Paperclip API URL, keys, `HERMES_HOME`, etc.).

### 4.2 `HERMES_HOME` (recommended)

Per [system architecture](../system-architecture.md), each agent should have an isolated home, e.g.:

```text
$DATA_DIR/hermes_homes/<company_id>/<agent_id>/
```

Pass that directory via `paperclip_env` or `workspace.env`, for example:

```json
"paperclip_env": {
  "HERMES_HOME": "/data/hermes_homes/00000000-0000-0000-0000-000000000001/00000000-0000-0000-0000-000000000002"
}
```

(Use real UUIDs matching `company_id` / `agent_id` in the body.)

### 4.3 PATH and Docker

- **Local uvicorn:** `hermes` (or your wrapper) must be on **`PATH`** for the user running the app, **or** set `"hermes": { "command": "/absolute/path/to/hermes" }` in the request body.
- **Docker:** install Hermes in the image or mount a binary and set `command` to that path.

---

## 5. Hermes stdout and telemetry (critical for US1)

After a successful subprocess run (not timeout), the bridge **parses the last line** of stdout. It **must** be:

```text
SUPER_ORG_TELEMETRY_JSON:<valid JSON object>
```

The JSON object **must** include:

- `session_id` (string)
- `usage`: `{ "input_tokens": <int>, "output_tokens": <int>, "total_tokens": <int> }`
- `cost_usd` (number or `null`)

Earlier lines are treated as the human-readable **summary**.

**Upstream `hermes` CLI may not emit this line.** Until Paperclip or Hermes adds it, options are:

1. **Integration tests** — use a **mock runner** (see `tests/integration/`) — no real Hermes.
2. **Manual dev** — use a **wrapper script** as `hermes.command` that runs the real Hermes, captures stdout, then **appends** the telemetry line (you fill `session_id` / tokens from Hermes logs if available, or placeholders for smoke tests).

If telemetry is missing or malformed, the bridge returns **502** `hermes_output_invalid`, persists a **failed** terminal job (for idempotent replay), and the same `Idempotency-Key` later returns **200** with that stored failure payload.

---

## 6. Paperclip setup (HTTP adapter → `super-org`)

US1 expects Paperclip (or any client) to call the bridge like a **custom HTTP executor**, not necessarily the stock `hermes_local` npm adapter (which spawns Hermes inside Paperclip). Conceptually:

### 6.1 Endpoint

- **URL:** `http://<super-org-host>:8080/v1/execute` (or TLS in production).
- **Method:** `POST`
- **Content-Type:** `application/json`

### 6.2 Headers (required)

| Header | Value |
|--------|--------|
| `Idempotency-Key` | Stable per logical run; **use Paperclip `run_id`** so retries replay safely. |
| `X-Paperclip-Run-Id` | Same UUID as `body.run_id` |
| `X-Paperclip-Agent-Id` | Same UUID as `body.agent_id` |
| `X-Paperclip-Company-Id` | Same UUID as `body.company_id` |
| `Authorization` | `Bearer <ADAPTOR_API_KEY>` **if** the key is set on the bridge |

Mismatch between headers and body → **400** `invalid_correlation`.

### 6.3 Body mapping (Paperclip → JSON)

Map your run/issue/agent model into the fields in [org-adaptor-execute.md](../../specs/001-platform-integration-spec/contracts/org-adaptor-execute.md). In particular:

- `workspace.cwd` — absolute path on the **super-org host** (or container filesystem).
- `limits.timeout_sec` / `grace_sec` / `max_iterations` — must satisfy Pydantic validation (`timeout_sec` ≥ 1, etc.).
- `hermes` — align `model`, `enabled_toolsets`, `prompt_template` with how you configured `hermes_local` today; `prompt_template` supports Python `.format` fields: `task_body`, `task_title`, `agent_name`, `run_id`.
- `paperclip_env` — pass through `PAPERCLIP_API_URL`, `PAPERCLIP_API_KEY`, `PAPERCLIP_RUN_ID`, etc., as **strings**.

### 6.4 Where to put the API key in Paperclip

This depends on your Paperclip deployment (env vars, Kubernetes secrets, adapter plugin config). You need:

1. A **secret value** shared with `ADAPTOR_API_KEY` on the bridge.
2. An **HTTP header** `Authorization: Bearer …` on adapter outbound requests.

If your adapter UI only supports “API key” fields, map that to the `Authorization` header in your gateway or adapter code.

---

## 7. Run the execution bridge locally

```bash
cd /path/to/super-org
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e ./shared -e ".[dev]"
uvicorn org_adaptor.main:app --host 0.0.0.0 --port 8080
```

On startup, lifespan opens `DATABASE_URL`, applies job-store schema, and binds routes.

---

## 8. Manual checks (ordered)

### 8.1 Health

```bash
curl -sS http://127.0.0.1:8080/healthz
curl -sS http://127.0.0.1:8080/readyz
```

### 8.2 Auth (only if `ADAPTOR_API_KEY` is set)

Without header → **401**:

```bash
curl -sS -o /dev/stderr -w "%{http_code}" -X POST http://127.0.0.1:8080/v1/execute \
  -H "Content-Type: application/json" \
  -d '{}'
```

With header → passes auth (may still fail validation).

### 8.3 Minimal valid execute (real Hermes)

1. Pick UUIDs for `run_id`, `company_id`, `agent_id`.
2. Ensure `workspace.cwd` exists.
3. Ensure `hermes.command` resolves and Hermes can run with your env.
4. Ensure stdout ends with `SUPER_ORG_TELEMETRY_JSON:…` (wrapper if needed).

Example skeleton (replace UUIDs, paths, and bearer token):

```bash
RUN_ID='aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee'
COMPANY_ID='11111111-2222-3333-4444-555555555555'
AGENT_ID='66666666-7777-8888-9999-aaaaaaaaaaaa'

curl -sS -X POST http://127.0.0.1:8080/v1/execute \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ADAPTOR_API_KEY" \
  -H "Idempotency-Key: $RUN_ID" \
  -H "X-Paperclip-Run-Id: $RUN_ID" \
  -H "X-Paperclip-Agent-Id: $AGENT_ID" \
  -H "X-Paperclip-Company-Id: $COMPANY_ID" \
  -d "{
    \"run_id\": \"$RUN_ID\",
    \"company_id\": \"$COMPANY_ID\",
    \"agent_id\": \"$AGENT_ID\",
    \"agent_name\": \"Test\",
    \"task_id\": null,
    \"task_title\": \"Hello\",
    \"task_body\": \"Say hello\",
    \"wake_reason\": \"issue_assigned\",
    \"workspace\": { \"cwd\": \"$(pwd)\", \"env\": {} },
    \"limits\": { \"timeout_sec\": 120, \"grace_sec\": 10, \"max_iterations\": 20 },
    \"hermes\": {
      \"command\": \"hermes\",
      \"model\": \"your-model-id\",
      \"persist_session\": true,
      \"skip_memory\": false,
      \"enabled_toolsets\": [],
      \"context_files\": [],
      \"extra_args\": [],
      \"prompt_template\": \"{task_body}\"
    },
    \"paperclip_env\": {}
  }"
```

### 8.4 Idempotency

Repeat the **same** `Idempotency-Key` and body after a **terminal** result → **200** with the **same** `job_id` and payload; Hermes should run **once** (unless the first attempt left the job non-terminal — then you may see **409**).

### 8.5 Job status and cancel

```bash
JOB_ID='<job_id from response>'
curl -sS "http://127.0.0.1:8080/v1/jobs/$JOB_ID" \
  -H "Authorization: Bearer YOUR_ADAPTOR_API_KEY"

curl -sS -X POST "http://127.0.0.1:8080/v1/jobs/$JOB_ID/cancel" \
  -H "Authorization: Bearer YOUR_ADAPTOR_API_KEY"
```

Cancel after success → **400** `job_already_terminal`.

### 8.6 Async stub

```bash
curl -sS -X POST http://127.0.0.1:8080/v1/execute/async \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ADAPTOR_API_KEY" \
  -H "Idempotency-Key: $RUN_ID" \
  -H "X-Paperclip-Run-Id: $RUN_ID" \
  -H "X-Paperclip-Agent-Id: $AGENT_ID" \
  -H "X-Paperclip-Company-Id: $COMPANY_ID" \
  -d '{ ... same body shape as /execute ... }'
```

Expect **202** `{"job_id":"...","status":"queued"}`. A second call with the same idempotency after a row exists may return **409** (stub behavior).

---

## 9. Automated tests (recommended)

From repo root:

```bash
source .venv/bin/activate
pip install -e ./shared -e ".[dev]"
pytest tests/unit tests/contract tests/integration -v
```

Notable areas:

| Area | Tests |
|------|--------|
| Idempotency + mock Hermes | `tests/integration/test_us1_execute_idempotent.py` |
| Auth, correlation, 502 + replay, concurrency | `tests/integration/test_us1_advanced.py` |
| Telemetry parser | `tests/unit/test_usage_parser.py` |
| Prompt template errors | `tests/unit/test_execute_prompt_template.py` |
| SQLite job store | `tests/unit/test_job_store_sqlite.py` |

Integration tests that use `httpx` + `asgi-lifespan` require dev deps from `pyproject.toml` (`pip install -e ".[dev]"`).

---

## 10. Troubleshooting

| Symptom | Likely cause |
|---------|----------------|
| Settings / env errors on startup | Missing required env vars; check §3.1. |
| 401 | `ADAPTOR_API_KEY` set but `Authorization` missing/wrong. |
| 400 `invalid_correlation` | Header UUIDs don’t match JSON body. |
| 400 `invalid_prompt_template` | `prompt_template` uses unknown `{placeholders}` or invalid `str.format` syntax. |
| 502 `hermes_output_invalid` | Last stdout line is not valid `SUPER_ORG_TELEMETRY_JSON:…`. |
| 409 `idempotency_conflict` | Same `Idempotency-Key` while a job is still **running** or **queued** (async). |
| Subprocess “file not found” | `hermes.command` not on `PATH` or wrong path in body. |
| Workspace errors | `workspace.cwd` does not exist on the bridge host. |
| Postgres errors in Compose | DB/user not created; add init SQL or use SQLite for bridge-only experiments. |

---

## 11. Checklist before calling it “US1 verified”

- [ ] `.env` complete; secrets not in git.
- [ ] `ADAPTOR_API_KEY` decision: off (dev) or on with Paperclip Bearer header.
- [ ] Hermes installed; `command` and `cwd` valid on the bridge runtime.
- [ ] `HERMES_HOME` (and any API keys Hermes needs) passed via `paperclip_env` / `workspace.env`.
- [ ] Telemetry line strategy in place for real runs (wrapper or upstream change).
- [ ] Paperclip HTTP adapter URL + headers aligned with §6.
- [ ] `pytest tests/unit tests/contract tests/integration` passes.
- [ ] Manual: one successful execute, one idempotent replay, one job GET, cancel behavior understood.

---

*Last updated: aligns with Phase 3 implementation in `src/org_adaptor/` (US1).*
