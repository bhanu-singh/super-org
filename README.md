# super-org

## Introduction

Running many AI agents without structure turns into manual coordination, brittle
one-off scripts, and knowledge trapped in isolated sessions. The requirements for
this system are to combine **company-level orchestration** (goals, roles, budgets,
heartbeats, approvals, audit) with **capable single-agent runtimes** that can remember,
use tools, and improve over time—not to pick only one of those worlds.

**Paperclip** is strong at the *control plane*: it behaves like an operating system
for an AI company—org chart, goal-driven work, spend limits, wake schedules,
dashboards, and traced decisions—so many agents can be aimed at a shared objective
instead of drifting in parallel.

**Hermes** is strong at the *employee plane*: a persistent worker with hierarchical
memory, session continuity, skill documents, and a real tool-and-execution surface
(terminal, files, browser, APIs). It is oriented toward an agent that *accumulates*
procedure and context rather than resetting every chat.

Neither product alone solves the full picture: Paperclip is not a deep Hermes-style
memory and skill runtime for every seat, and Hermes is not a multi-company
orchestrator with Paperclip’s governance and assignment model. **super-org** is the
**adaptor and platform layer** between them: it translates orchestration jobs into
Hermes-shaped work, runs bounded executions safely, and (in the full architecture)
feeds shared memory, policy, and evaluation so workers do not become silos. What you
get is a path to **Paperclip-directed Hermes employees**—structured operations from
the top, capable and persistent execution at the edge—implemented as a monorepo
with an HTTP **execution bridge** (Python package `org_adaptor`, Compose service
**`super-org`**), plus services for memory, policy, and evaluation.

Repositories: [bhanu-singh/super-org](https://github.com/bhanu-singh/super-org) ·
[Paperclip](https://github.com/paperclipai/paperclip) ·
[Hermes](https://github.com/NousResearch/hermes-agent)

## Documentation

- [System architecture](docs/system-architecture.md) — components, APIs, deployment
- [Requirements](docs/requirements.md)
- [Paperclip ↔ Hermes integration](docs/paperclip-hermes-integration.md)
- [Feature spec & plan](specs/001-platform-integration-spec/spec.md)
- [Local quickstart](specs/001-platform-integration-spec/quickstart.md)
- [Testing Phase 3 / US1 (Hermes, Paperclip, API keys)](docs/guides/us1-phase3-testing.md)

## Submodules

Vendor trees are git submodules — see [.gitmodules](.gitmodules) and
[docs/submodules.md](docs/submodules.md).

```bash
git submodule update --init --recursive
```

Pin `paperclip` and `hermes-agent` to approved tags or commits for releases; record
upgrades in `docs/adr/` per project rules.

## Quick start

```bash
./bootstrap.sh
```

Or: `docker compose up --build` (Paperclip image build can take several minutes).

## Layout

- `src/org_adaptor/` — execution bridge (FastAPI, Phase 2+)
- `memory-broker/`, `policy-engine/`, `eval-engine/` — platform services
- `shared/` — shared Python types
- `config/` — `roles.yaml`, `policies.yaml`, company defaults
- `migrations/` — SQL migrations for the execution bridge
- `tests/` — unit, contract, integration, e2e

## Python (local dev)

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -e ./shared
pip install -e ".[dev]"
ruff check .
pytest tests/unit -q
```
