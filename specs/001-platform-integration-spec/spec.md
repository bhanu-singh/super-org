# Feature Specification: Super-Org AI Company Platform

**Feature Branch**: `001-platform-integration-spec`  
**Created**: 2025-03-27  
**Status**: Draft  
**Input**: User description: "read docs/requirements.md and system-architecture.md for detailed specs and create specs in very details"

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Assign work and receive a completed agent result (Priority: P1)

An operator uses the orchestration layer to assign a goal or task to a role-backed
employee. The integration layer turns that assignment into work for the agent
runtime, runs it within agreed limits, and returns a structured outcome (status,
summary, usage, and references to artifacts) so orchestration can close or update
the task without manual file shuffling.

**Why this priority**: Without this loop the product delivers no value; every other
capability presumes a reliable execute-and-return path.

**Independent Test**: Assign a single task to one employee profile, observe a
terminal state (success or controlled failure), and confirm orchestration receives
exactly one completion for that assignment when the same run is retried (idempotent).

**Acceptance Scenarios**:

1. **Given** a company, an active employee mapped to a role, and a task with title
   and body, **When** orchestration triggers execution, **Then** the employee runs once
   and orchestration receives a result bundle with status, summary, and correlation
   identifiers linking back to the task and run.
2. **Given** the same orchestration run identifier is submitted twice, **When** the
   second submission arrives, **Then** the platform returns the same outcome without
   starting a second agent run.
3. **Given** a long-running task, **When** the operator requests cancellation,
   **Then** the run stops within the configured grace period and orchestration sees a
   cancelled or failed terminal state with an auditable reason.

---

### User Story 2 - Persistent employee identity and session continuity (Priority: P2)

Each organizational role maps to a stable employee record with its own isolated
memory, skills, workspace roots, and tool permissions. Across restarts and repeated
tasks, the same employee accumulates context instead of behaving like a brand-new
worker every time.

**Why this priority**: Persistent identity is required for memory, skills, cost
attribution, and trustworthy governance.

**Independent Test**: Register employees for three roles, complete two tasks for one
employee, restart integration services, run a third task, and confirm prior session
continuity behavior matches policy (single long-lived session vs per-task session)
without cross-employee home directory sharing.

**Acceptance Scenarios**:

1. **Given** a registered employee, **When** a task executes, **Then** the employee’s
   workspace, memory scope, and tool permissions match the role template and do not
   leak another employee’s files.
2. **Given** session persistence is enabled for an employee, **When** sequential tasks
   run, **Then** the second task can reuse the same session identifier unless an
   operator policy forces a new session.
3. **Given** a server restart, **When** work resumes, **Then** employee registry rows
   and home paths are unchanged and tasks continue under the same stable identifiers.

---

### User Story 3 - Governance before side effects (Priority: P3)

Before any agent run, the policy layer evaluates tool access, spend limits, task
scope fit for the role, and approval class for the intended action. Risky work is
blocked or routed to soft or hard approval; operators can pause employees, revoke
skills, disable tools, flag toxic memory, force reruns, or reassign tasks.

**Why this priority**: Multi-agent autonomy without gates creates safety and
compliance risk.

**Independent Test**: Attempt a task classified as hard approval from a low-trust
role; confirm execution does not start until approval is recorded. Trigger a budget
ceiling and confirm new runs are refused with a clear operator-facing reason.

**Acceptance Scenarios**:

1. **Given** a task whose action class requires hard approval, **When** execution is
   requested, **Then** orchestration receives a pending-approval outcome and no agent
   run starts until approval is resolved.
2. **Given** accumulated spend for an employee exceeds the configured cap, **When** a
   new run is requested, **Then** the platform refuses the run and records the
   decision in an audit trail.
3. **Given** an operator issues a pause for an employee, **When** the next run is
   requested, **Then** the run is rejected or queued with an explicit paused reason
   until lifted.

---

### User Story 4 - Shared company memory (Priority: P4)

After runs, the platform extracts new knowledge from each employee’s local notes and
related artifacts, classifies scope (private, team, company) and sensitivity,
deduplicates, and stores searchable company-approved items. Before the next run,
relevant snippets are packaged within a token budget and supplied as read-only
context so later tasks benefit without copying databases by hand.

**Why this priority**: Prevents silos and implements the “learn once, reuse”
objective of the AI company model.

**Independent Test**: Employee A completes a task that produces a promotable
memory; after approval it appears in search; Employee B receives a later task whose
pre-run context includes that knowledge; confirm B never sees private-only items from
A unless policy allows.

**Acceptance Scenarios**:

1. **Given** a completed run produced new local memory entries, **When** collection
   runs, **Then** only deltas since the last snapshot are ingested and tagged with
   source employee, task, run, and company.
2. **Given** an item approved for company scope, **When** another employee in the
   same company starts a related task, **Then** the pre-run context packet includes
   that item within the configured size budget and respects role memory permissions.
3. **Given** confidential content is detected, **When** classification runs, **Then**
   the item is marked confidential, access-controlled, and excluded from broader
   retrieval until explicitly approved.

---

### User Story 5 - Skill candidates, evaluation, and publication (Priority: P5)

When employees create or improve reusable skill artifacts locally, the platform can
evaluate them against benchmarks, compare to a no-skill baseline, scan for unsafe
instructions or secrets, and move approved skills through publication stages.
Published skills are distributed to eligible employees so they appear in normal
skill discovery without editing upstream agent packages.

**Why this priority**: Controlled self-improvement avoids company-wide propagation of
bad habits.

**Independent Test**: Create a skill candidate from one employee, fail evaluation
once, fix and pass, publish, confirm a second employee’s next run sees the skill in
their allowed catalog.

**Acceptance Scenarios**:

1. **Given** a new skill file appears after a run, **When** evaluation runs, **Then**
   a pass/fail decision is recorded with criteria scores and reviewer type
   (automated or human).
2. **Given** a skill passes evaluation and approval, **When** publication completes,
   **Then** eligible employees receive a copy under a shared namespace and the event
   is auditable.
3. **Given** a skill is deprecated, **When** distribution runs, **Then** new runs no
   longer surface it as active guidance while history remains traceable.

---

### User Story 6 - Quality evaluation of tasks and knowledge (Priority: P6)

Each completed task is scored against acceptance criteria, cost, duration, retries,
and policy incidents. Memory items and skills undergo quality checks (factuality
against sources, duplication, sensitivity, usefulness, freshness) so dashboards and
operators can trust aggregates.

**Why this priority**: Prevents silent degradation as autonomy increases.

**Independent Test**: Submit runs with and without meeting acceptance text; confirm
different evaluation outcomes. Ingest two near-duplicate memories and confirm
deduplication or supersession links appear in records.

**Acceptance Scenarios**:

1. **Given** a finished task with stated acceptance criteria, **When** evaluation
   runs, **Then** the system records whether criteria appear met, a quality score, and
   whether human correction was needed.
2. **Given** a memory item ingested from a run with artifacts, **When** memory
   evaluation runs, **Then** factuality and scope checks produce a stored decision
   and rejection reasons when failing.
3. **Given** operators open history for an employee, **When** they filter by type,
   **Then** they see task, skill, and memory evaluations with timestamps and
   correlation to tasks.

---

### User Story 7 - Observable, restart-safe operations (Priority: P7)

Operators can trace a single assignment from orchestration through execution to
memory and evaluation using shared correlation identifiers. Job state survives
process restarts; duplicate completions cannot be written back; degraded modes (for
example missing optional services) behave according to documented safety defaults.

**Why this priority**: Production operability and debugging depend on traceability and
predictable failure behavior.

**Independent Test**: Execute a run with trace identifiers set; collect logs or
exported events and verify the same identifiers appear across stages. Restart the
execution bridge mid-queue and confirm reconciler or timeout rules reach a terminal
job state without duplicate orchestration completions.

**Acceptance Scenarios**:

1. **Given** any stage emits a log line for a run, **When** operators search by run or
   task identifier, **Then** they can follow the path across services within one
   correlation scheme.
2. **Given** shared knowledge services are unavailable, **When** a run is requested,
   **Then** execution follows the documented default (for example continue without
   shared context vs fail closed for policy) and the outcome states the degradation
   clearly to orchestration.
3. **Given** a stale in-flight job after a crash, **When** timeout elapses, **Then**
   the job is marked failed or timed out exactly once and orchestration is updated
   accordingly.

---

### User Story 8 - One-company MVP bootstrap for developers (Priority: P8)

A new engineer checks out the supervisor repository, uses documented environment
templates, and starts a local stack with orchestration, integration services, agent
runtimes, database, cache, and optional object storage so the MVP stories (assign
task, persist memory, approval on risky action) can be demonstrated without custom
infrastructure.

**Why this priority**: Reduces time-to-first-success and proves deployment
requirements are real, not theoretical.

**Independent Test**: Follow the local setup guide on a clean machine, run the
bootstrap script, execute the P1 scenario end-to-end, and tear down without manual
data repair.

**Acceptance Scenarios**:

1. **Given** a fresh clone with pinned upstream dependencies, **When** the operator
   runs the documented bootstrap command, **Then** all required services reach
   healthy readiness within a documented time budget on reference hardware.
2. **Given** integration hot reload is enabled in development, **When** a developer
   edits bridge code, **Then** changes apply without rebuilding the entire stack.
3. **Given** secrets are required, **When** the operator copies example environment
   files, **Then** every service documents required variables and no secrets are
   committed to the repository.

---

### Edge Cases

- **Idle heartbeat vs task assignment**: Runs without a task identifier still respect
  policy and must not corrupt session mapping or duplicate idempotent completions.
- **Null or malformed task body**: Scope validation and injection scanning reject or
  quarantine suspicious content before tools run.
- **Workspace missing on worker host**: Execution fails fast with an explicit error
  to orchestration rather than starting a partial run.
- **Session store lost**: Stale session identifiers are discarded and a new session
  is created without merging unrelated histories.
- **Concurrent runs per employee**: Platform enforces a documented concurrency policy
  (queue vs reject) to avoid conflicting writes to the same home directory.
- **Multi-company**: Identifiers namespace all data paths and queries; later phases
  expand isolation testing; MVP assumes one active company configuration.
- **Downstream approval timeout**: Long-pending approvals do not leave jobs stuck
  without operator-visible status and eventual timeout or cancel semantics.

## Requirements *(mandatory)*

### Functional Requirements

**Orchestration alignment**

- **FR-001**: The platform MUST register role-backed employees with the orchestration
  layer so tasks can target stable identities.
- **FR-002**: The platform MUST translate orchestration task metadata (company,
  task, role, budgets, approvals context, parent goals) into a canonical internal
  work packet consumed by the runner.
- **FR-003**: The platform MUST return terminal status, summaries, cost signals,
  artifact references, and governance events in forms orchestration can persist.
- **FR-004**: The platform MUST support wake or schedule signals that align with
  orchestration heartbeats without requiring manual process management per task.

**Execution bridge**

- **FR-005**: The platform MUST offer synchronous execution for bounded-duration work
  and asynchronous execution with status polling or callback for long work.
- **FR-006**: The platform MUST honor idempotency per orchestration run identifier so
  retries do not double-execute agent work.
- **FR-007**: The platform MUST enforce per-run time limits, graceful cancellation
  with a configurable grace window, and bounded concurrency for agent processes.
- **FR-008**: The platform MUST inject task context safely, select resume vs new
  session per documented policy, and pass workspace targets and supplemental context
  files to the agent runtime.
- **FR-009**: The platform MUST capture logs, tool traces, artifacts, usage, and
  session identifiers from each run for evaluation and audit.

**Policy and governance**

- **FR-010**: The platform MUST maintain role-based tool allowlists and deny
  disallowed tools before execution starts.
- **FR-011**: The platform MUST enforce spend ceilings per employee and stop or refuse
  work when exceeded.
- **FR-012**: The platform MUST classify actions into autonomous, soft approval, and
  hard approval classes and block or escalate accordingly.
- **FR-013**: The platform MUST validate that task scope matches the employee role
  and workspace boundaries.
- **FR-014**: The platform MUST scan externalized task and context text for prompt
  injection patterns and flag or reject high-risk content.
- **FR-015**: The platform MUST record immutable audit logs for policy decisions,
  overrides, memory promotion, and skill publication.
- **FR-016**: Operators MUST be able to pause employees, revoke skills, disable
  tools, mark memory toxic, force reruns, and reassign tasks with each action
  reflected in audit history.

**Memory broker**

- **FR-017**: The platform MUST ingest agent-produced notes, summaries, and skill
  files after runs, using snapshot diffs to avoid reprocessing unchanged content.
- **FR-018**: The platform MUST classify each item into private, team, or company
  scope and assign type, sensitivity, and team tags using configurable rules.
- **FR-019**: The platform MUST deduplicate exact matches and merge or link semantic
  near-duplicates with supersession metadata.
- **FR-020**: The platform MUST generate embeddings or equivalent semantic indexes and
  maintain full-text search for recall.
- **FR-021**: The platform MUST run an approval workflow before company-wide
  visibility for sensitive classes of knowledge.
- **FR-022**: Before each run, the platform MUST build a ranked context packet within
  a configurable token budget respecting role read permissions.
- **FR-023**: Published skills MUST be distributed to eligible employees’ skill
  directories so discovery works uniformly without per-agent manual installs.

**Evaluation**

- **FR-024**: The platform MUST evaluate each completed task against acceptance
  criteria, quality, latency, cost, retries, and policy incidents.
- **FR-025**: The platform MUST evaluate skill candidates with benchmark scenarios, a
  no-skill baseline comparison, and safety scanning before promotion.
- **FR-026**: The platform MUST evaluate memory items for factuality, scope,
  duplication, sensitivity, usefulness, and freshness where applicable.
- **FR-027**: The platform MUST retain evaluation history queryable by employee,
  task, and artifact type for dashboards.

**Events and integration contracts**

- **FR-028**: The platform MUST publish lifecycle events for task assignment and
  update, approval requirements, job start, completion, failure, memory ingestion,
  skill candidacy, promotion, policy violations, and distribution completion.
- **FR-029**: Each event MUST carry correlation identifiers, company scope, and
  timestamps suitable for cross-service tracing.

**Data model (logical)**

- **FR-030**: The platform MUST persist companies, employees, task bindings, memory
  items, skill assets, and evaluation records with the attributes needed for search,
  governance, and rollback (including content hashes, approval states, quality
  scores, and publication states).

**Repository and documentation**

- **FR-031**: The repository MUST pin upstream orchestration and agent dependencies to
  known versions and support independent upgrades with an ADR trail.
- **FR-032**: The repository MUST include architecture, setup, deployment, secrets,
  role templates, task lifecycle, memory model, governance, troubleshooting, and
  upgrade guides plus diagrams for components, task sequence, memory flow, approvals,
  and deployment topology.
- **FR-033**: Every deployable component MUST ship an example environment template
  listing required configuration without embedding real secrets.

**Testing expectations (behavioral)**

- **FR-034**: Automated verification MUST cover policy decisions, mapping and packet
  builders, classifiers, and promotion filters in isolation.
- **FR-035**: Stable payload compatibility checks MUST guard orchestration-facing and
  runner-facing message shapes across releases.
- **FR-036**: Multi-service automated verification MUST cover orchestration-to-completion
  paths, approval-gated paths, restart and resume, and retrieval after promotion.
- **FR-037**: Full-journey scenarios MUST include engineer work handoff, draft work
  requiring approval, skill evaluation and promotion, and cross-employee reuse of
  company memory.

**Non-functional (behavioral outcomes)**

- **FR-038**: Job and employee state MUST survive normal service restarts without
  inconsistent terminal outcomes.
- **FR-039**: Write-backs to orchestration MUST be idempotent so duplicate completion
  signals cannot create conflicting task states.
- **FR-040**: Under reference local conditions, dispatch from assignment to agent start
  MUST complete within five seconds; simple tasks SHOULD emit a first partial update
  within thirty seconds; typical company memory retrieval for context building SHOULD
  stay under half a second at normal load.
- **FR-041**: The MVP MUST support at least ten concurrent agent workers and allow
  horizontal scaling of stateless integration tiers behind shared storage.
- **FR-042**: Secrets MUST live outside source control; confidential memory MUST be
  encrypted at rest and access-controlled; workspaces MUST not be globally readable
  across roles.

### Key Entities

- **Company**: Logical tenant with name, external orchestration reference, and policy
  profile; namespaces employees, tasks, memory, and skills.
- **Employee**: Stable worker identity mapping orchestration agent identifier to role,
  display name, home path, session identifier, model selection, tool policy set,
  memory scope, and lifecycle status.
- **Task binding**: Link from orchestration task to assigned employee, execution state,
  budget cap, workspace descriptor, and result bundle reference.
- **Work packet**: Canonical structure carrying job identifier, company and employee
  identifiers, goal context, limits, memory references, workspace, requested outputs,
  and runtime configuration needed for one execution attempt.
- **Memory item**: Searchable knowledge unit with content, summary, hashes, scope,
  type, sensitivity, tags, quality and approval state, optional supersession link, and
  provenance (source employee, task, run).
- **Skill asset**: Named reusable guidance with owner, version, content hash,
  publication state, evaluation counters, and applicability metadata.
- **Evaluation record**: Target type (task run, skill, memory), criteria, scores,
  decision, reviewer type, notes, and timestamps for history and dashboards.
- **Policy profile**: Role tool access, approval class mappings, spend limits, scope
  rules, and escalation targets used before each run.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: In the MVP configuration, operators can assign a task in orchestration
  and receive a terminal result with summary and identifiers within one end-to-end
  flow without manual file copying.
- **SC-002**: Repeating the same orchestration run identifier produces the same
  terminal outcome and does not start additional agent work (100% idempotent replay
  in conformance tests).
- **SC-003**: For simple reference tasks under local conditions, operators observe
  initial partial progress or heartbeat within thirty seconds in at least ninety
  percent of trials.
- **SC-004**: Under normal load, building a pre-run context packet completes in under
  half a second for at least ninety-five percent of measured retrieval requests in
  characterization runs.
- **SC-005**: After an approved company memory item is published, a different
  employee in the same company receives task context containing that knowledge in at
  least ninety percent of relevant retrieval scenarios tested.
- **SC-006**: Hard-approval-class work items do not execute agent side effects before
  approval in one hundred percent of negative tests.
- **SC-007**: At least ten concurrent employees can run without data cross-talk, as
  verified by isolation tests on home paths and memory scopes.
- **SC-008**: One hundred percent of policy denials, approvals, promotions, and
  operator overrides sampled in tests appear in immutable audit logs with correct
  correlation identifiers.
- **SC-009**: A new developer completes documented local bootstrap and executes the
  primary assign-to-complete scenario on first attempt within a single working session,
  measured during onboarding dry runs.
- **SC-010**: Operator-visible error messages for refused runs state the governance
  reason (budget, approval, scope, pause) without exposing secrets, in one hundred
  percent of reviewed failure scenarios.

## Assumptions

- Orchestration is provided by an existing vendor control plane (see repository
  requirements and architecture documents) that calls the integration bridge with
  operator-managed credentials; modifying that vendor product is out of scope for MVP.
- Agent runtime is provided by an existing vendor worker process with a documented
  entry point; persistent state lives in per-employee isolated home directories;
  modifying that vendor runtime is out of scope for MVP.
- MVP targets one active company with three role archetypes (executive, engineer,
  researcher) before expanding marketing and additional isolation cases.
- Operators accept that some upstream capabilities may evolve; internal contracts are
  owned by this repository and shield orchestration from incidental upstream changes.
- Authentication between services is basic API keys or signed requests in MVP;
  stronger mutual TLS may arrive in later production-hardening phases.
- External model and embedding providers are available where automated evaluation and
  semantic retrieval require them; outages surface as documented degraded modes.
