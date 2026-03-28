# Requirements Document: AI Company Integration System

## 1. Project Overview

### 1.1 Business Objective
Build a monorepo-style supervisor repository that deploys and operates a hybrid AI company system where:
- An orchestration layer manages companies, goals, roles, budgets, heartbeats, approvals, and dashboards
- Individual AI agent runtimes act as specialized workers (CEO assistant, engineer, marketer, researcher, operations agent)
- A custom integration service translates orchestration models into agent job execution
- A shared memory and governance layer prevents workers from becoming isolated knowledge silos
- A repeatable local and server deployment model is supported

### 1.2 Core Problem Statement
Current AI agent systems suffer from:
- Manual coordination of multiple agents leading to chaos
- Lack of persistent memory across sessions
- No structured organizational hierarchy or governance
- Isolated knowledge that cannot be shared across agents
- No self-improvement or skill accumulation capabilities
- Inability to scale from single-agent to multi-agent company operations

---

## 2. System Requirements

### 2.1 Orchestration Layer Requirements
The system must provide company-level orchestration capabilities including:
- Company creation and management
- Company goal and subgoal definition
- Role definition (CEO, CTO, Engineer, Marketing Lead, etc.)
- Role hierarchy with reporting lines
- Agent lifecycle management (create, pause, resume, terminate)
- Heartbeat-driven work cycles on configurable schedules
- Budget limits per agent with automatic stopping at limits
- Approval gates for risky actions
- Multi-company isolation support
- Traced decisions with immutable audit logs
- Dashboard for monitoring tasks, decisions, costs, and logs

### 2.2 Agent Runtime Requirements
Each AI agent worker must support:
- Persistent memory between jobs and sessions
- Role-specific skill growth over time
- Role/persona configuration files
- Isolated workspace per worker
- Recall of prior relevant work
- Optional subagent spawning for parallel internal execution
- Optional scheduling and gateway interfaces for auxiliary workflows
- Tool execution capabilities (terminal, browser, file system, APIs)
- Session continuity across reboots

### 2.3 Self-Improvement Requirements
The system must support agent self-improvement through:
- Persistent agent state across heartbeats
- Runtime skill injection without retraining
- Agent hiring requests with approval queues
- Accumulation of context and operational knowledge
- Skill document creation from solved problems
- Reuse of past solutions instead of rethinking
- Procedural memory similar to human learning

---

## 3. Functional Requirements

### 3.1 Repository Structure Requirements
The repository must support both development and deployment with the following mandatory layout:
- Orchestration layer folder (vendor-provided, pinned to known commits/tags)
- Agent runtime folder (vendor-provided, pinned to known commits/tags)
- Integration services folder (custom bridge service)
- Company memory services folder
- Infrastructure folder (Docker Compose, Kubernetes, scripts, environment templates)
- Documentation folder (architecture, decisions, operations, API)
- Tests folder (unit, contract, integration, end-to-end)

Repository management requirements:
- Must pin dependencies to known commits or tags
- Must support updating dependencies independently
- Must include Architecture Decision Records (ADR) directory
- Must include .env.example files for every service
- Must include one-command local bootstrap script

### 3.2 Deployment Requirements

#### 3.2.1 Local Development Deployment
Must support:
- Docker Compose based startup
- Hot reload for integration services
- Local orchestration server
- Local agent runtime instances
- Local PostgreSQL database
- Local Redis or message queue
- Local object store or filesystem artifact store

#### 3.2.2 Server Deployment
Must support:
- Linux VM deployment
- Separate persistent volumes
- Restart-safe agent memory directories
- Restart-safe orchestration database and file storage
- TLS termination
- Backup and restore capabilities

#### 3.2.3 Isolation Model
Agent workers must not share the same home directory. Each role needs:
- Isolated memory
- Isolated skill folder
- Isolated workspace
- Isolated allowlist and tool permissions

### 3.3 Integration Layer Requirements

#### 3.3.1 Orchestration Adapter Service
Purpose: Translate orchestration model into job envelopes for agent execution.

Must do:
- Register agent-backed workers with orchestration layer
- Receive or poll heartbeat/task assignments
- Map task metadata into agent prompts/context files
- Start or wake the appropriate agent worker
- Collect agent outputs
- Transform outputs back into orchestration-readable task updates
- Publish status, artifacts, costs, and exceptions

Inputs:
- Company ID
- Task/issue ID
- Role/agent ID
- Heartbeat event
- Budget context
- Approvals context
- Parent/goal context

Outputs:
- Agent job request
- Agent execution mode
- Result bundle
- Status transitions
- Governance event requests

#### 3.3.2 Agent Runner Service
Purpose: Provide controlled execution wrapper around agent runtime.

Must do:
- Launch agent per role profile
- Inject task context safely
- Decide whether to resume existing conversation/session or start new one
- Pass workspace target and context files
- Collect logs, stdout/stderr, tool traces, artifacts, and skill delta information
- Enforce timeout, cancellation, retries, and policy constraints

Execution modes:
- Interactive-run emulation
- Headless task run
- Scheduled auxiliary job
- Delegated subagent run
- Maintenance run for memory compression or skill cleanup

#### 3.3.3 Memory Broker Service
Purpose: Connect local agent memory with shared company memory.

Must do:
- Ingest agent-produced outputs, summaries, and skills
- Classify as personal-to-agent or promotable-to-company
- Create embeddings and metadata
- Store searchable summaries
- Expose retrieval APIs
- Supply compact context packets for future jobs

Required memory classes:
- Private role memory (stays with employee only)
- Team memory (shared within function like engineering or marketing)
- Company memory (shared across all workers after approval)
- Sensitive/confidential memory (encrypted, access-controlled, auditable)

#### 3.3.4 Policy Engine
Purpose: Make agent autonomy safe and predictable.

Must do:
- Define allowed tools per role
- Set cost ceilings
- Restrict side-effecting actions
- Require approval for risky actions
- Validate task scope
- Reject prompt injection from external artifacts
- Decide whether agent-generated skill can be promoted

#### 3.3.5 Evaluation Engine
Purpose: Prevent "self-improving" from becoming "self-corrupting."

Must do:
- Score task results
- Compare with acceptance criteria
- Check regression against previous runs
- Evaluate promoted skills before company-wide activation
- Maintain pass/fail history per role and skill
- Expose metrics for dashboards

### 3.4 Task Lifecycle Requirements

#### 3.4.1 End-to-End Task Flow
The lifecycle must support:
1. Goal or task creation in orchestration layer
2. Task assignment to a role
3. Integration resolves role to agent worker profile
4. Orchestration context transformed into agent job packet
5. Agent resumes or starts execution
6. Agent uses local memory, skills, and tools
7. Agent creates artifacts, summaries, or candidate skills
8. Integration captures outputs
9. Policy engine decides: auto-complete, request approval, escalate, or reject
10. Orchestration layer updated with: task status, summary, cost, evidence, artifact links
11. Memory broker ingests approved knowledge
12. Evaluation engine scores the run
13. Important learnings become company memory or promoted reusable skill

#### 3.4.2 Task Packet Schema
Must define canonical internal schema including:
- Job ID (UUID)
- Company ID
- Agent ID
- Task ID
- Employee role
- Employee instance ID
- Goal context (company goal, project goal, task goal)
- Constraints (budget limit, time limit, approval mode)
- Memory context (private, team, company memory references)
- Workspace (path, branch)
- Requested outputs (summary, artifact links, status, cost breakdown, candidate skills)

### 3.5 Role Model Requirements

#### 3.5.1 Role Templates
Must bind:
- Organizational role
- Agent personality/profile
- Toolset
- Workspace root
- Skill domains
- Autonomy level
- Escalation targets
- Memory permissions

Required roles:
- CEO/Executive: high-level planning, low direct tool privileges, approval rights, reads broad company memory, cannot write deployment artifacts directly
- CTO/Technical Lead: architecture planning, code review, may access engineering team memory, limited deploy approval
- Engineer: code changes, test execution, branch-level tool access, reads engineering memory and task-specific company memory
- Marketer: campaign planning, content drafting, no infrastructure access, own skill lane
- Researcher: data gathering and synthesis, no production-write actions

#### 3.5.2 Worker Identity Mapping
Must maintain stable mapping table:
- Agent ID → Worker Profile → Filesystem Home → Tool Policy → Memory Scope

This ensures same "employee" persists over time rather than being re-created as fresh runtime each task.

### 3.6 Memory Requirements

#### 3.6.1 Local Agent Memory
Each employee must retain:
- Session continuity
- Role instructions
- Local skills
- User/team interaction context
- Prior task summaries

#### 3.6.2 Shared Company Memory
Must add:
- Relational metadata database
- Vector index or semantic index
- Full-text search index for exact recall
- Object store for raw artifacts

Index fields:
- Memory ID
- Source agent
- Source task
- Company ID
- Team scope
- Created timestamp
- Memory type
- Confidentiality level
- Tags
- Embedding pointer
- Validation status
- Quality score
- Superseded by reference

Memory ingestion pipeline:
- Collect agent outputs
- Extract candidate knowledge units
- Classify
- Deduplicate
- Summarize
- Embed/index
- Apply approval workflow
- Publish availability

#### 3.6.3 Skill Promotion Pipeline
Must support promotion stages:
- Draft
- Evaluated
- Approved
- Published
- Deprecated
- Archived

Promotion criteria:
- Repeated success across tasks
- Clear domain applicability
- No policy violations
- No confidential leakage
- Measurable performance gain

### 3.7 Tooling and Permissions Requirements

#### 3.7.1 Tool Isolation
Each agent worker must have:
- Role-specific tool allowlist
- Sandbox or limited filesystem scope
- Command approval rules
- Network policy restrictions where possible

#### 3.7.2 Workspace Management
Each task must execute in controlled workspace:
- Per-project root
- Optional per-task branch or temp clone
- Artifact upload directory
- Read/write boundaries

#### 3.7.3 External Platform Gateways
Must support messaging gateways and cron scheduling as optional extensions:
- Telegram/Slack approval requests
- Daily executive summary
- Nightly knowledge consolidation
- Weekly performance audit

---

## 4. API Requirements

### 4.1 Internal Integration APIs
Must define stable APIs including:
- POST /jobs: Create agent execution request from orchestration task
- POST /jobs/{id}/cancel: Cancel or interrupt running agent job
- GET /jobs/{id}: Execution status
- POST /results: Submit agent result bundle
- POST /memory/ingest: Ingest approved memory items
- POST /skills/promote: Promote local agent skill to shared catalog
- GET /employees: List mapped agent workers
- POST /employees/{id}/heartbeat: Wake or schedule worker
- POST /policy/evaluate: Check whether intended action is allowed

### 4.2 Event Contracts
Must use internal event bus with events:
- paperclip.task.assigned
- paperclip.task.updated
- paperclip.approval.required
- hermes.job.started
- hermes.job.completed
- hermes.job.failed
- memory.item.ingested
- skill.candidate.created
- skill.promoted
- policy.violation.detected

---

## 5. Data Model Requirements

### 5.1 Core Entities
Must include at minimum:

**Company**
- ID
- Name
- Orchestration company reference
- Policy profile

**Employee**
- ID
- Orchestration agent reference
- Agent profile name
- Role
- Status
- Home directory
- Current model
- Tool policy set

**Task Binding**
- Orchestration task reference
- Assigned employee
- Execution state
- Budget cap
- Workspace
- Result bundle reference

**Memory Item**
- Content hash
- Summary
- Source references
- Scope
- Quality score
- Approval state

**Skill Asset**
- Name
- Owner employee
- Company applicability
- Version
- Evaluation metrics
- Publication state

**Evaluation Record**
- Job ID
- Criteria
- Scores
- Reviewer type
- Decision

---

## 6. Non-Functional Requirements

### 6.1 Reliability
- All job state must survive service restarts
- Agent worker identities must be persistent
- Task results must be idempotently written back to orchestration layer
- No duplicate completion events

### 6.2 Performance
- Task dispatch latency under 5 seconds locally
- Summary result within first partial update under 30 seconds for simple tasks
- Retrieval of top company memories under 500 ms for normal load

### 6.3 Scalability
- Support at least 10 concurrent agent workers in v1
- Support horizontal scaling of integration APIs
- Support one company initially, multi-company later

### 6.4 Security
- Secret storage outside repository
- Role-based access to memory scopes
- Encrypted confidential memory
- Audit log for memory promotion and policy overrides
- No direct access from all roles to all workspaces

### 6.5 Observability
- Structured logs
- Trace IDs across orchestration task → integration job → agent run
- Cost attribution per role and task
- Memory ingestion metrics
- Skill promotion metrics
- Evaluation regression dashboards

---

## 7. Governance Requirements

### 7.1 Approval Classes

**Class A: Fully Autonomous**
- Reading code
- Drafting internal notes
- Summarizing docs
- Preparing plans

**Class B: Soft Approval**
- Opening PR drafts
- Generating customer-facing content drafts
- Promoting skill to team memory

**Class C: Hard Approval**
- Production deploy
- Spending money
- Sending external email/messages
- Deleting data
- Changing model or policy baseline
- Publishing official company memory

### 7.2 Human Override
Must support:
- Pause employee
- Revoke a skill
- Disable tool access
- Mark memory as toxic/stale
- Force rerun task with different model
- Reassign task to another worker

---

## 8. Evaluation Requirements

### 8.1 Task Success Evaluation
For each completed task record:
- Acceptance criteria met or not
- Quality score
- Latency
- Cost
- Retries
- Policy incidents
- Human correction needed

### 8.2 Skill Evaluation
Before promotion:
- Test on benchmark tasks
- Compare against no-skill baseline
- Ensure no hallucinated steps
- Ensure no secrets or unsafe instructions

### 8.3 Memory Quality Evaluation
Check:
- Factuality
- Scope
- Duplication
- Sensitivity
- Usefulness
- Freshness

---

## 9. Testing Requirements

### 9.1 Unit Tests
- Policy decisions
- Mapping logic
- Packet builders
- Memory classifiers
- Skill promotion filters

### 9.2 Contract Tests
- Orchestration adapter request/response compatibility
- Agent runner compatibility
- Memory broker schema stability

### 9.3 Integration Tests
- Orchestration task to agent completion
- Approval-required flow
- Restart and resume flow
- Shared memory retrieval after promotion

### 9.4 End-to-End Tests
Scenario examples:
- "Engineer completes coding task and writes summary back"
- "Marketer creates campaign draft requiring approval"
- "Agent-generated skill gets evaluated then promoted"
- "Company memory helps second employee solve similar task faster"

---

## 10. Documentation Requirements

### 10.1 Must-Have Documents
- System architecture overview
- Local setup guide
- Deployment guide
- Secrets guide
- Role template guide
- Task lifecycle guide
- Memory model guide
- Governance guide
- Troubleshooting guide
- Upgrade guide for dependencies

### 10.2 Must-Have Diagrams
- Component diagram
- Sequence diagram for task execution
- Memory flow diagram
- Approval flow diagram
- Deployment topology diagram

---

## 11. MVP Scope

### 11.1 MVP Components
- One company instance
- Three agent workers: executive, engineer, researcher
- One integration API
- One shared company memory database
- One policy engine with simple allow/approval rules
- One evaluation pipeline for task completion
- Local Docker Compose deployment

### 11.2 MVP Success Criteria
- Orchestration layer can assign task to agent employee
- Agent can complete task and return result
- Local memory persists across reruns
- Approved learnings can be stored in shared company memory
- Later task can retrieve that company memory
- Risky actions require approval

---

## 12. Phase Roadmap

### Phase 1: Basic Bridge
- Orchestration task → Agent execution
- Result writeback
- Persistent worker identities

### Phase 2: Memory and Skills
- Shared memory
- Skill candidate extraction
- Evaluation and promotion flow

### Phase 3: Governance and Dashboards
- Policy engine
- Approval workflows
- Metrics and traces

### Phase 4: Production Readiness
- High availability deployment
- Backups
- Multi-company isolation
- Stronger security boundaries

---

## 13. Risks and Constraints

### 13.1 Identified Risks
- **Memory contamination**: Weak promotion process can turn one bad agent habit into company-wide knowledge
- **Role drift**: Engineer worker may slowly accumulate planning behavior that belongs to CTO unless role prompts and permissions are strict
- **Silent tool overreach**: Without proper tool permission isolation, agent can act outside intended boundaries
- **Tight-coupling to upstream internals**: Direct binding to unstable internal APIs will cause maintenance burden with every upstream update

### 13.2 Constraints
- Orchestration layer is not primarily designed as public API-first service (yet)
- Agent runtime currently runs in CLI mode and Gateway mode with no external programmatic way to start sessions, send messages, or observe state (RPC mode is proposed feature)
- No stable public API exists for either dependency
- Auth system may be basic
- Not designed for multi-tenant SaaS out of the box
- System is experimental/early-stage (2026)
- Not fully autonomous (still needs supervision)

---

## 14. Technology Constraints

### 14.1 Orchestration Layer
- Node.js backend
- React UI dashboard
- PostgreSQL or embedded PGlite database
- HTTP endpoints used by React UI

### 14.2 Agent Runtime
- Python-based
- CLI entry point: `hermes chat -q "..."`
- Gateway entry point: `hermes gateway`
- Config and persistent state stored in `~/.hermes/`
- Subprocess wrapper is current reliable integration method

### 14.3 Integration Layer
- Must be custom-built
- Recommended: Rust + Axum for strong systems control
- Alternative: TypeScript/Node.js for smoother orchestration layer alignment
- Must maintain stable internal contracts regardless of upstream changes
