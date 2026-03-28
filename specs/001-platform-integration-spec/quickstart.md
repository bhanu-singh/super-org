# Quickstart: local MVP (Super-Org platform)

**Plan**: [plan.md](./plan.md)  
**Architecture reference**: `docs/system-architecture.md` §16

## Prerequisites

- Docker and Docker Compose v2
- Git with submodule support
- 16 GB RAM recommended (multiple services + Hermes children)
- Hermes binary available in the execution-bridge image or host mount (Compose
  `build.context: .`, `dockerfile: Dockerfile` at repo root)

## 1. Clone and submodules

```bash
git clone <repo-url> super-org
cd super-org
git submodule update --init --recursive
```

Pin `paperclip/` and `hermes-agent/` to tags documented in the repo README or
release notes.

## 2. Environment files

Copy each service example and fill secrets (no real keys in git):

```bash
cp .env.example .env
cp memory-broker/.env.example memory-broker/.env
cp policy-engine/.env.example policy-engine/.env
cp eval-engine/.env.example eval-engine/.env
```

The execution bridge uses the **repository root** `.env` / `.env.example` (no nested
service folder).

Required categories:

- Database URLs (PostgreSQL; pgvector image)
- Redis URL for event bus
- Adaptor API keys / HMAC secret for Paperclip → adaptor
- Embedding provider key for memory-broker (if semantic features enabled)
- LLM judge configuration for eval-engine

## 3. Bootstrap stack

```bash
./bootstrap.sh   # if present; otherwise:
docker compose -f docker-compose.yml up --build
```

Wait until:

- Compose service **`super-org`** (image built from repo root) `/readyz` returns 200
- Paperclip UI/API reachable on documented port
- PostgreSQL and Redis healthy

## 4. Configure Paperclip HTTP adapter

Point agent `adapterType: http` to `https://<host>:8080/v1/execute` (or local
`http://localhost:8080/v1/execute` for dev). Set timeouts ≥ adaptor `timeout_sec` +
ingress margin. Ensure workspace `cwd` exists **on the host running the execution
bridge** (same machine or volume as repo-root service; volume or bind mount).

## 5. Register three MVP employees

Use orchestration UI or API to create agents matching roles in `config/roles.yaml`
(executive, engineer, researcher). Confirm `employees` table rows exist after first
touch or via admin sync job.

## 6. Verify primary path (P1)

1. Assign a simple task to the engineer agent.
2. Confirm terminal result in Paperclip with `job_id` and `session_id`.
3. Replay same `run_id` with `Idempotency-Key` — expect identical result, no second
   Hermes process.

## 7. Verify governance (P3)

Trigger a task classified as hard approval; expect **202** / approval pending with
no execution. Approve in UI; rerun or resume per orchestration rules.

## 8. Verify memory (P4)

Complete a task that adds a `MEMORY.md` entry; confirm broker collector runs (event
or synchronous hook); search published company memory; assign follow-up task to
another agent and inspect context file list in adaptor logs.

## 9. Run automated tests

```bash
# From repo root once test layout exists
pytest tests/unit tests/contract -q
docker compose -f docker-compose.yml -f docker-compose.test.yml run --rm integration-tests
```

## Troubleshooting

- **Hermes not found**: Mount binary or install in adaptor image; check `readiness`
  probe.
- **Workspace missing**: Fast fail — create path or sync git workspace sidecar.
- **Policy denies everything**: Seed `config/policies.yaml` and role toolsets.
- **Broker down**: Runs continue with `degraded.memory_broker` in response metadata;
  fix Postgres/pgvector connectivity.

## Next steps

- `/speckit.tasks` — implementation task breakdown
- Hardening: mTLS, HA Postgres, reconciler cron for stale jobs, ACP backend (see
  architecture §19)
