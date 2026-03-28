# Paperclip ↔ Hermes integration interface

This document defines how **[Paperclip](https://github.com/paperclipai/paperclip)** acts as the **organizational orchestrator** (companies, goals, org chart, heartbeats, budgets, approvals, audit) and **[Hermes Agent](https://github.com/NousResearch/hermes-agent)** acts as a **specialized employee runtime** (tools, persistent memory, skills, session search, delegation, MCP). It aligns with `docs/requirements.md` §2–4 and reflects the upstream **first-party bridge**: [`hermes-paperclip-adapter`](https://github.com/NousResearch/hermes-paperclip-adapter) (npm: `hermes-paperclip-adapter`), which Paperclip’s server already wires as adapter type `hermes_local`.

---

## 1. Responsibility split

| Concern | Paperclip (control plane) | Hermes (employee plane) |
|--------|---------------------------|-------------------------|
| Company / org chart / roles | Owns | Consumes as text context in prompts |
| Tasks, checkout, status | Owns issues + runs | Completes work; may call Paperclip API if equipped |
| Heartbeats & wake policy | Owns (`timer`, `assignment`, `on_demand`, `automation`) | One **bounded execution** per wake (`hermes chat -q`, session resume) |
| Budget hard-stop | Enforces | Reports usage; adapter parses cost/tokens |
| Approvals (governance) | Gates risky org actions | Can receive `PAPERCLIP_APPROVAL_*` env when wake is approval-driven |
| Audit / tickets / traces | Stores runs, logs, transcripts | Emits stdout/stderr + tool traces inside process |
| Persistent **employee** memory & skills | Optional mirror via your Memory broker | Primary store under per-agent `HERMES_HOME` / `~/.hermes` pattern |
| Tool breadth | Indirect (adapter `enabledToolsets`, cwd, env) | Owns 30+ tools, MCP, subagents |

---

## 2. Primary integration surface: `hermes_local`

Paperclip resolves `adapterType` + `adapterConfig`, then calls the adapter’s `execute()` with an `AdapterExecutionContext` (run id, agent, runtime, merged `context`, logging callbacks). See [Adapters overview](https://github.com/paperclipai/paperclip/blob/master/docs/adapters/overview.md).

The Hermes adapter:

- Spawns the **Hermes CLI** in **single-query** mode (`hermes chat -q …`).
- Supports **`persistSession`** so each heartbeat can **`--resume`** the same Hermes session (maps to your requirements §2.2 / §3.4.1 step 5–7).
- Exposes **toolset allowlists** (`enabledToolsets` / `disabledToolsets`) for role-shaped employees.
- Accepts **`promptTemplate`** with Paperclip variables (`{{taskTitle}}`, `{{taskBody}}`, `{{runId}}`, etc.) — this is the **stable “job envelope”** surface without forking either repo.

**Illustrative `adapterConfig`** (shape per [adapter README](https://www.npmjs.com/package/hermes-paperclip-adapter)):

```json
{
  "model": "anthropic/claude-sonnet-4",
  "maxIterations": 50,
  "timeoutSec": 300,
  "graceSec": 10,
  "persistSession": true,
  "skipMemory": false,
  "enabledToolsets": ["terminal", "file", "web"],
  "hermesCommand": "hermes",
  "contextFiles": ["/path/to/company/AGENTS.md"],
  "extraArgs": [],
  "env": {},
  "promptTemplate": "…"
}
```

### 2.1 Paperclip-injected environment (closed loop)

On each run, Paperclip can expose (see [How agents work](https://github.com/paperclipai/paperclip/blob/master/docs/guides/agent-developer/how-agents-work.md)):

| Variable | Use for Hermes integration |
|----------|----------------------------|
| `PAPERCLIP_AGENT_ID` | Stable employee id → map to `HERMES_HOME` or workspace |
| `PAPERCLIP_COMPANY_ID` | Company scoping for memory broker keys |
| `PAPERCLIP_API_URL` | Base URL for task API from inside Hermes (via skill/MCP) |
| `PAPERCLIP_API_KEY` | Short-lived JWT for agent API calls |
| `PAPERCLIP_RUN_ID` | Correlate logs ↔ Paperclip run |
| `PAPERCLIP_TASK_ID` | Map to issue / task packet id |
| `PAPERCLIP_WAKE_REASON` | Policy hints (assignment vs timer) |
| `PAPERCLIP_APPROVAL_ID` / `PAPERCLIP_APPROVAL_STATUS` | Governance wake |

**Per-employee Hermes home (recommended):** set `env.HERMES_HOME` (or equivalent Hermes config) in `adapterConfig` so each Paperclip agent has **isolated** memory, skills, and workspace — matching `requirements.md` §3.2.3 and §3.5.2.

---

## 3. Task packet ↔ Paperclip ↔ Hermes mapping

Your canonical **task packet** (`requirements.md` §3.4.2) maps to upstream fields as follows:

| Task packet field | Paperclip source | Hermes delivery |
|-------------------|------------------|-----------------|
| Job / run id | `runId` | Prompt + `PAPERCLIP_RUN_ID` |
| Company / agent id | Agent record | Env vars + prompt |
| Goal context | Issue hierarchy, project, company mission | `promptTemplate` + optional `contextFiles` |
| Constraints | `timeoutSec`, budget, approval mode | Adapter timeout; budget enforced by Paperclip; approvals via wake + env |
| Memory references | *(custom)* Memory broker | Injected as files or prompt sections before spawn |
| Workspace | Execution workspace `cwd` | Hermes `terminal` / `read_file` roots |
| Requested outputs | Issue acceptance criteria | Explicit instructions in template (“return: summary, artifact paths, status”) |

---

## 4. Detailed control: operation matrix

Use this when tuning **how much autonomy** each “Hermes employee” has.

| Control | Where configured | Effect |
|---------|------------------|--------|
| Wake only when assigned | Paperclip runtime: `wakeOnAssignment` | Avoids idle token burn |
| Scheduled polling | `intervalSec` + heartbeat enabled | Hermes checks board / cleans up on a cadence |
| Max wall time | `timeoutSec` / `graceSec` | Hard cap per heartbeat |
| Max reasoning steps | `maxIterations` | Caps tool loops inside Hermes for cost |
| Tool surface | `enabledToolsets` / `disabledToolsets` | Role-based least privilege (engineer vs marketer) |
| Model / provider | `model` / `provider` | Per-role routing |
| Session continuity | `persistSession` | Same employee “remembers” across heartbeats |
| Hermes memory off | `skipMemory` | Ephemeral employee (debug or untrusted task) |
| Git isolation | `worktreeMode` | Safer concurrent tasks |
| Extra policy | `extraArgs`, `env` | CLI flags, `HERMES_HOME`, feature flags |
| Human-readable procedure | `contextFiles` | Injects `AGENTS.md`, playbooks, company memory snippets |

For **org-wide governance**, keep high-risk actions in Paperclip (approvals, budget pause) and use Hermes for execution + local reasoning; do not duplicate approval logic only inside Hermes unless you also enforce it in Paperclip.

---

## 5. Hermes self-learning ↔ company knowledge

Hermes’s loop (skills from experience, memory nudges, session search, optional Honcho user modeling) lives **inside the employee**. Your `requirements.md` §3.6–3.7 and §8 want **company-visible, evaluated** knowledge. Treat that as a **promotion pipeline**, not a raw copy of `~/.hermes`.

| Hermes capability | Employee-local value | Company integration pattern |
|-------------------|----------------------|-----------------------------|
| Autonomous / curated **skills** | Reuse on similar tasks | Post-run: diff `skills/` → **candidate skill** → Evaluation engine → Memory broker “published” catalog |
| **MEMORY.md** / memory tools | Long-horizon continuity | Extract summaries with scope tags (private / team / company) |
| **session_search** (FTS5) | Cross-session recall | Optional: broker indexes **exported** summaries only |
| **delegate_task** (subagents) | Parallel internal work | Still one Paperclip run; attribute cost to parent `runId` |
| **MCP** | Extend tools | Mount MCPs consistent with Paperclip policy engine |

**Practical pattern:** after `AdapterExecutionResult`, your **Integration / Memory broker** service:

1. Reads Hermes-produced artifacts (stdout summary, files under workspace, optional structured `resultJson` if adapter provides it).
2. Classifies: private vs promotable (`requirements.md` §3.3.3).
3. Runs **Evaluation engine** before company-wide activation (`requirements.md` §8.2).

Hermes continues to **self-improve locally** even when promotion is disabled; Paperclip decides what becomes **org truth**.

---

## 6. Closing the loop: Hermes → Paperclip API

Paperclip agents are expected to **call the API** using `PAPERCLIP_API_URL` and `PAPERCLIP_API_KEY` ([How agents work](https://github.com/paperclipai/paperclip/blob/master/docs/guides/agent-developer/how-agents-work.md)). For Hermes, implement this as:

- A **Hermes skill** or **MCP tool** that wraps “list issues / claim task / post comment / attach artifact”, or  
- A thin **Python helper** in the task workspace loaded via `contextFiles`.

That gives **detailed control** in Paperclip (checkout semantics, budgets) while Hermes remains the **tooling-heavy** worker.

---

## 7. Alternative deployment patterns

| Pattern | When to use | Sketch |
|---------|-------------|--------|
| **A. Co-located `hermes_local`** | Dev, single VM, employees on same host as Paperclip | Current default; adapter spawns CLI |
| **B. `http` adapter + remote runner** | Hermes on GPU box / VPS | Small HTTP service receives Paperclip webhook, runs `hermes chat -q`, returns stdout + metrics |
| **C. Gateway + human channels** | Telegram/Slack ops | Hermes `hermes gateway` sidecar; **not** the same code path as `hermes_local`; use for notifications / approvals feeding back into Paperclip via your integration service |

Pattern B is the closest answer to `requirements.md` §13.2 (“no stable programmatic API”) **without** waiting on upstream RPC: **you** own the HTTP contract at the bridge.

---

## 8. Event and API contract (integration service)

Align internal events with `requirements.md` §4.2:

- Map Paperclip webhooks / internal bus → `paperclip.task.*`, `paperclip.approval.*`.
- Map adapter lifecycle + runner → `hermes.job.*`.
- Map broker decisions → `memory.item.ingested`, `skill.promoted`, `policy.violation.detected`.

Suggested REST surface (your §4.1) remains the **integration service** boundary so neither vendor’s internals becomes the contract.

---

## 9. Sequence: assignment → Hermes heartbeat → writeback

```mermaid
sequenceDiagram
  participant PC as Paperclip
  participant AD as hermes_local adapter
  participant HM as Hermes CLI
  participant MB as Memory broker (your service)

  PC->>PC: Issue assigned / wake merged
  PC->>AD: execute(context + promptTemplate)
  AD->>HM: spawn hermes chat -q (+ resume if persistSession)
  Note over HM: Tools, memory, skills, optional delegate_task
  HM-->>AD: stdout/stderr, session id, usage
  AD-->>PC: AdapterExecutionResult
  PC->>PC: Update issue, cost, run record
  opt Promotion path
    PC->>MB: POST /memory/ingest or skill candidate
    MB->>MB: classify, evaluate, approve
  end
```

---

## 10. Gaps and evolution

| Gap | Mitigation |
|-----|------------|
| `hermes_local` has no `listSkills` / `syncSkills` in Paperclip’s registry (unlike Claude/Codex) | Use Hermes-native skill dirs + your broker; or extend adapter package upstream |
| Hermes “RPC mode” still emerging per `requirements.md` §13.2 | Prefer **CLI + session resume** or **your HTTP runner** as the stable contract |
| Double source of truth (Paperclip task state vs Hermes memory) | Paperclip owns **workflow truth**; Hermes owns **tactic execution + local learning**; broker owns **shared knowledge** |

---

## 11. References

- [system-architecture.md](./system-architecture.md) — End-to-end architecture: execution bridge (Compose `super-org`), memory broker, policy engine, eval engine, event bus, role model, deployment, monorepo layout  
- [paperclipai/paperclip](https://github.com/paperclipai/paperclip) — orchestration, heartbeats, adapters  
- [NousResearch/hermes-agent](https://github.com/NousResearch/hermes-agent) — employee agent, skills, memory, gateway  
- [NousResearch/hermes-paperclip-adapter](https://github.com/NousResearch/hermes-paperclip-adapter) — `hermes_local` implementation (`hermes chat -q`, session persistence, toolsets)  
- Internal: `docs/requirements.md` — full system requirements and MVP scope  
