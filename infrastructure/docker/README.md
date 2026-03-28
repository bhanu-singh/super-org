# Docker images

## Build order

1. **Upstream** (optional for platform-only dev): `paperclip` from `./paperclip`
   (submodule). Large Node build; not required to build `super-org` stack alone.
2. **Execution bridge**: context **repository root** (`docker-compose.yml` service
   `super-org`), `Dockerfile` at root.
3. **memory-broker**, **policy-engine**, **eval-engine**: each from its subdirectory.

## Volumes

| Volume           | Used by     | Purpose                                      |
|------------------|------------|-----------------------------------------------|
| `super-org-data` | `super-org` | `DATA_DIR`: `hermes_homes/`, job store, etc. |
| `workspaces`     | `super-org` | Git workspaces / task `cwd` mounts          |
| `pg-data`        | `postgres`  | PostgreSQL + pgvector                        |
| `redis-data`     | `redis`     | Event bus / cache                            |

Hermes homes live under `$DATA_DIR/hermes_homes/{company_id}/{agent_id}/` per
`docs/system-architecture.md`.

## Compose service name

The Paperclip-facing HTTP service is **`super-org`** (not a nested `org-adaptor/`
folder). Internal DNS: `http://super-org:8080` from other containers on the default
network.

## PostgreSQL (MVP caveat)

The sample `docker-compose.yml` uses one Postgres cluster; services reference distinct
database URLs (`memory`, `policy`, `eval`, `superorg`). Add an init script under
`infrastructure/docker/postgres-init/` (or a single shared DB for local dev) before
expecting connections to succeed end-to-end.
