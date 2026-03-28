




Can you access github 

Yes, I can help you with GitHub 👍

Here’s what I can do:

Explain repositories, code, or concepts from GitHub

Help you write, debug, or improve code

Guide you on using GitHub (repos, commits, branches, PRs, etc.)

Review code if you paste it here

Open and read public GitHub links you share

What I cannot do directly:

Access your private GitHub account or repos unless you paste content or connect tools

Log in or perform actions (like pushing code) on your behalf

👉 If you share a GitHub link or code, I can analyze it and help you step-by-step.

What do you want to do with GitHub?


Read this https://github.com/paperclipai/paperclip

Here’s a clear breakdown of the repo you shared 👉
🔗 https://github.com/paperclipai/paperclip

🧠 What Paperclip actually is
Paperclip is an open-source platform to run a “company made of AI agents.”

Think of it like this:

👉 If a single AI agent = an employee
👉 Paperclip = the entire company structure + management system

It’s built as:

Node.js backend

React UI dashboard 

🚀 Core idea (very important)
Instead of using one AI (like ChatGPT), Paperclip lets you:

👉 Run multiple AI agents together
👉 Give them roles (CEO, developer, marketer, etc.)
👉 Assign them a shared business goal

Example:

Goal: “Build a SaaS app to €1M revenue”

AI CEO → plans strategy

AI engineers → write code

AI marketers → create campaigns

All coordinated automatically.

⚙️ Key features
🏢 1. AI Organization (Org chart)
You define roles like CEO, CTO, engineers

Agents report to each other like a real company 

🎯 2. Goal-driven system
Everything is tied to a main objective

Prevents random or useless AI actions 

💰 3. Budget control
Set spending limits per agent

Prevents huge API bills (very practical) 

🔄 4. “Heartbeat” scheduling
Agents wake up periodically

Check tasks, act, report progress 

📊 5. Dashboard + monitoring
See:

Tasks

Decisions

Costs

Logs (audit trail)

🔌 6. Bring your own AI
You can plug in:

Claude

Codex

Cursor

Other agents

Everything works together in one system 

🧩 What problem it solves
Without Paperclip:

You run many agents manually

Chaos 😵‍💫 (no coordination)

With Paperclip:

It becomes a structured AI workforce

👉 It’s basically:

“Operating system for AI companies” 

🧪 Real-world use cases
🚀 Start a startup with minimal human effort

🧑‍💻 Automate coding + product building

📈 Marketing + content pipelines

🔍 Research + business analysis

⚠️ Important reality check
This is:

🧪 Very new (2026)

🧩 Still experimental / early-stage

💥 Not fully autonomous (still needs supervision)

🧠 Simple analogy
Concept	Human company	Paperclip
Employees	People	AI agents
Manager	CEO	AI CEO
Tasks	Assigned manually	Auto-assigned
Tools	Slack, Jira	Paperclip dashboard
Goal	Business objective	Same
💡 Why this matters (for you 👀)
Since you're into:

Rust

AI agents

building systems

👉 This is exactly the direction industry is moving:
multi-agent systems + orchestration

👍 My honest take
Paperclip is:

🔥 Conceptually powerful

🧠 Architecturally important

⚠️ Still immature

👉 But learning this gives you a huge edge in AI engineering.

If you want, I can:

Explain its architecture (how agents talk)

Show how to build something similar in Rust

Compare it with LangGraph (which you’re already exploring)

Just tell me 👍


Can I connect my app via rest api to paperclips backend 

Yes — you can connect your app to Paperclip via a REST API, but there’s an important nuance:

👉 Paperclip is not primarily designed as a public API-first service (yet)
👉 It’s mainly an internal orchestration backend + UI

So the answer is:

✅ Short Answer
✔️ Yes, technically possible
⚠️ But you’ll likely need to use internal/private endpoints or extend it yourself

🔍 What exists in Paperclip backend
From the repo structure of Paperclip:

It has a Node.js backend

That backend already exposes HTTP endpoints (used by its React UI)

👉 So internally, it is a REST-like system

🧩 How you can integrate
Option 1 — Use existing backend endpoints (quick hack)
You can:

Run Paperclip locally

Inspect API calls (browser dev tools → Network tab)

Call same endpoints from your app

Typical endpoints (expected pattern):

POST /agents
POST /tasks
GET /tasks/:id
POST /runs
👉 This is the fastest way

⚠️ Downsides:

No official docs

API may change anytime

Option 2 — Extend backend (recommended)
Since it's open-source:

👉 You can modify backend to expose clean APIs like:

POST /api/v1/goal
POST /api/v1/agent
POST /api/v1/task
GET  /api/v1/status
This is best if you want:

Stability

Production usage

Integration with your Rust app (which you’re building 👀)

Option 3 — Use it as a service layer
Architecture idea for you:

Your Rust App
     ↓
REST API (you control)
     ↓
Paperclip Backend
     ↓
AI Agents
👉 You treat Paperclip like an AI execution engine

⚙️ Example integration flow
Let’s say your app wants to run a task:

1. Send goal
POST /goal
{
  "objective": "Build candle ecommerce landing page"
}
2. Create agents
POST /agent
{
  "role": "frontend developer"
}
3. Trigger execution
POST /run
4. Fetch results
GET /logs
GET /tasks
⚠️ Important limitations
❌ No stable public API (yet)

❌ Auth system may be basic

❌ Not designed for multi-tenant SaaS (out of the box)

💡 My suggestion (based on your goals)
Since you are:

building AI systems

using Rust

thinking about agents

👉 Best approach:

✔️ Use Paperclip as inspiration / engine
✔️ Wrap it with your own API layer
✔️ Or rebuild lightweight version in Rust

🧠 Advanced idea (very relevant for you)
You could build:

👉 “Paperclip-compatible Rust backend”

Your Rust server = API + orchestration

Paperclip = optional UI / experimentation

👍 Final verdict
✔️ Yes — you can connect via REST
⚠️ But it’s not plug-and-play yet
🔥 Best path = extend + wrap it yourself

If you want, I can:

Map actual endpoints from the repo (deep dive)

Design a clean API spec for your Rust integration

Help you build a minimal Paperclip-like system

Just tell me 👍


Does this have self improving capabilities 


Thought for 36s
Not in the strong sense of “it rewrites itself and gets smarter on its own.”

What Paperclip clearly supports is:

persistent agent state across heartbeats, so agents continue work without starting from scratch each time, 

runtime skill injection, meaning agents can pick up Paperclip workflows and project context at runtime without retraining, 

agent hiring requests, where agents can propose creating subordinates, but those hires go through an approval queue rather than happening as unchecked self-modification. 

So my read is:

Yes, a little: it can become more capable operationally by accumulating context, using skills, delegating, and proposing org changes. 

No, not really: I do not see evidence in the repo/docs you shared of built-in:

automatic model fine-tuning,

autonomous prompt optimization loops,

self-rewriting core backend code,

or a native eval→learn→update pipeline that would count as true self-improvement. The docs actually emphasize “runtime skill injection … without retraining,” which points more to contextual adaptation than learned improvement. 

So the safest conclusion is:

Paperclip is an orchestration layer with adaptive behavior, not a self-improving learning system. It helps agents persist, coordinate, and evolve their org structure under governance, but it does not appear to ship with built-in autonomous self-improvement of the underlying models or platform. 

If you want, I can inspect its API/docs next and tell you how to add a proper self-improvement loop on top of Paperclip.


Explain how it manages its memory explain in detail 


Thought for 30s
Yes. Based on the current README and docs, Paperclip’s “memory” is mostly operational memory, not a fancy learned memory system. It remembers work through persisted sessions, task records, comments, documents, and goal hierarchy. What it does not appear to have yet is a built-in shared long-term memory layer for all agents. 

Here’s the clean way to think about it:

1) The main memory primitive is session persistence
Paperclip runs agents in short bursts called heartbeats. After each heartbeat, the adapter captures output, costs, and session state, and the server stores that state for the next wake. The docs say the adapter serializes session state such as a Claude Code session ID and restores it on the next heartbeat, so the agent can continue without rereading everything from scratch. 

So the loop is basically:

agent wakes

Paperclip injects runtime identity and context

agent works

adapter extracts session state

Paperclip stores it

next heartbeat restores that state. 

That means Paperclip memory is not “the model learned something permanently.” It is more like checkpointed working memory for the external agent runtime. 

2) It also uses the task itself as memory
Paperclip treats each issue/task as a durable memory container. During the heartbeat protocol, the agent is expected to fetch the issue and its comments to understand context before acting. The docs explicitly tell agents to read the issue and comments, and to read ancestor tasks to understand why the task exists. 

So, for a given task, memory is spread across:

the issue title and description,

the comment thread,

parent/ancestor issues,

current status,

assignee and ownership,

attached documents and attachments. 

This is important because Paperclip’s memory is heavily workflow-shaped. It remembers what happened by storing it in the work artifact itself, instead of only hiding it inside a model context window. 

3) Comments are a big part of its memory model
Agents are supposed to post progress updates and blockers back to the issue. The task workflow docs show examples like posting partial progress now and continuing next heartbeat, or marking a task blocked with an explanatory comment. Those comments become the next agent-readable memory trail. 

In practice, that means comments function as:

episodic memory: “what happened last time”

coordination memory: “what another agent or manager said”

handoff memory: “why the task changed status or got reassigned.” 

This is powerful for auditability, but also noisy. It is human-readable and traceable, not especially compact or structured. The open issue about shared pipeline state even calls out that today agents often pass data via unstructured issue comments, which is fragile and token-inefficient. 

4) Documents give it a more structured, revisioned memory layer
Paperclip also has issue documents like plan, design, or notes. These are revisioned text artifacts with optimistic concurrency using baseRevisionId, so changes are versioned and stale writes can fail with 409 Conflict. 

This matters because documents act like a more stable memory than comments:

comments = running conversation/history

documents = canonical evolving artifact

revisions = memory over time with rollback-style safety. 

So if an agent is building a plan over several heartbeats, the real memory may live less in its session and more in a persistent issue document.

5) Goal hierarchy is used as semantic memory
The README says context flows from the task through the project and company goals, and tasks carry full goal ancestry so agents can see the “why,” not just the immediate task title. The task-management docs also show task hierarchy explicitly. 

That means Paperclip stores not just “what am I doing?” but also “why am I doing it?” That is a kind of semantic memory:

company goal

parent task

current issue

comments/documents under that issue. 

This is one of the smarter parts of the system. It reduces the chance that an agent forgets higher-level intent when resuming work later.

6) The server is the persistence layer, not the model
Architecturally, Paperclip is a Node/Express server backed by PostgreSQL or embedded PGlite. The run record, costs, and session state are stored server-side. Locally, the README says a Node process manages embedded Postgres and local file storage; in production you point it at your own Postgres. 

So memory lives outside the model in persistent infrastructure:

DB for entities and run state

local or external storage for artifacts

issue threads/documents for workflow memory

adapter-captured session state for continuation. 

That is why Paperclip can say sessions persist across reboots. It is persisting application state, not relying on the agent process to stay alive. 

7) What it seems to not have yet
This is the key limitation.

There are open GitHub issues proposing:

shared pipeline state on issues, so multiple agents can read/write structured JSON for a task, and

a cross-agent long-term memory store, namespaced by company, for reusable learnings across sessions. 

Those issues explicitly say the current system has:

per-agent runtime state (agentRuntimeState.stateJson)

per-task sessions (agentTaskSessions)

but no shared long-term memory store where agents can persist and retrieve learnings across sessions. 

That strongly suggests today’s Paperclip memory is:

good at resuming

good at auditing

good at task continuity

not yet strong at collective memory across agents. 

8) So what is the real memory architecture?
A useful mental model is:

Layer A — Working memory
Adapter-level session state restored next heartbeat. Example: session ID or runtime continuation token. 

Layer B — Task memory
Issue title, description, status, comments, parent tasks, mentions, documents, attachments. 

Layer C — Organizational memory
Audit logs, run history, costs, approvals, governance trail. This is memory for operators and debugging more than for agent reasoning. 

Missing Layer D — Shared long-term knowledge memory
A structured cross-agent store for reusable facts/strategies/patterns. The repo’s open issues indicate this is proposed, not established. 

9) Strengths of this design
It has a few real advantages.

First, it is recoverable. If an agent process dies, the system still has task state, comments, documents, and stored session data. 

Second, it is auditable. Because memory is stored in visible system records, a human can inspect why an agent did something. The README emphasizes immutable audit logs and traced conversations. 

Third, it is adapter-agnostic. Since the adapter serializes and restores session state, the memory mechanism is not tied to one model vendor. 

10) Weaknesses of this design
The main weakness is that a lot of memory is currently textual and fragmented.

An agent may need to reconstruct context from:

comments,

issue description,

parent tasks,

documents,

its restored session. 

That is workable, but not ideal for multi-agent coordination. The open “shared pipeline state” issue exists precisely because passing information through comments is lossy and forces agents to parse natural language instead of consuming structured state. 

Bottom line
Paperclip manages memory mainly through persisted session state plus durable workflow records.

It remembers by:

restoring the agent’s prior session on the next heartbeat,

storing work context in issues/comments/documents,

preserving goal ancestry for “why” context,

and logging runs for audit/debugging. 

It does not appear to currently have a mature built-in shared long-term memory system across agents; the repo’s own open issues show that structured cross-agent memory and shared pipeline state are still proposed additions. 

I can also map this into a Rust-style architecture diagram for you and show how you would implement a better memory system on top of Paperclip.


Now read this https://github.com/NousResearch/hermes-agent

Here’s a deep, accurate breakdown of the repo you shared 👉
🔗 https://github.com/NousResearch/hermes-agent

🧠 What Hermes Agent actually is
Hermes Agent (by Nous Research) is:

👉 A persistent, self-improving AI agent that lives on your machine

Unlike Paperclip (company of agents), Hermes is:

🧍 One long-lived agent that learns over time

It’s designed to fix the biggest problem in AI today:

❌ “AI forgets everything after each session”
✅ Hermes: “AI remembers and improves continuously” 

🔥 Core concept (this is the key difference)
Paperclip vs Hermes (important)
System	Philosophy
Paperclip	Many agents + orchestration
Hermes	One agent + long-term memory + learning
👉 Hermes is closer to:

“AI teammate that evolves with you”

🧠 Hermes memory system (VERY important)
This is where Hermes is completely different and much more advanced than Paperclip

🧩 1. Multi-level memory architecture
Hermes uses a hierarchical memory system:

🔹 A. Short-term memory
Normal LLM context (like chat)

Used for immediate tasks

🔹 B. Persistent memory (cross-session)
Stored on disk

Remembers:

your projects

preferences

environment

👉 This is why it “continues where it left off” 

🔹 C. Skill-based memory (most important)
This is the killer feature

👉 When Hermes solves a problem:

It writes a Skill Document

These are:

Markdown files

Searchable

Reusable

Example:

"How to deploy Rust API to AWS"
"How to fix WebSocket DID issue"
👉 Next time:

It searches its own skills

Reuses solution instead of rethinking

✔️ This is procedural memory (like humans) 

🧠 2. Learning loop (this is real “self-improvement”)
Hermes actually has a feedback loop:

Step-by-step:
Solve a task

Extract pattern

Store as skill

Retrieve skill later

Perform faster + better

👉 That means:

It doesn’t just remember — it gets better over time

This is explicitly described as:

“autonomously develop new capabilities” 

🧠 3. Not just RAG (very important distinction)
Most systems:

store chunks in vector DB

retrieve random context

Hermes instead:

❌ Not just “retrieve text”
✅ Builds structured knowledge (skills)

👉 This avoids:

fragmented memory

irrelevant retrieval

🧠 4. Memory types inside Hermes
You can think of it like human brain:

Type	Hermes equivalent
Working memory	chat context
Episodic memory	session history
Procedural memory	skill documents
Semantic memory	project understanding
⚙️ Other important capabilities
🔁 1. Persistent agent (always running)
Lives on your machine/server

Doesn’t “reset”

Keeps growing

👉 “gets more capable the longer it runs” 

🔀 2. Sub-agents
Can spawn parallel workers

Each has its own context

👉 Similar to Paperclip but lighter

⏰ 3. Automation (cron + tasks)
Schedule tasks like:

reports

backups

monitoring

🌐 4. Real-world execution
Terminal access

Browser automation

File system access

👉 This is a real agent, not just chat

🧠 Architecture (simplified)
You
 ↓
Hermes Agent (persistent process)
 ↓
Memory System
   ├── session memory
   ├── skill documents
   ├── environment context
 ↓
Tools
   ├── terminal
   ├── browser
   ├── APIs
 ↓
Subagents (optional)
⚠️ Limitations (important)
Even though it's powerful:

🧪 Still early-stage (2026)

⚙️ Requires setup (not plug-and-play SaaS)

🧠 “Learning” = structured memory, not model retraining

🔐 Runs locally → you manage infra

💡 Why this matters (for YOU 👀)
This is extremely relevant to your interests:

You are working on:

AI agents

Rust systems

orchestration

👉 Hermes shows a different direction than Paperclip:

Paperclip direction:
multi-agent orchestration

Hermes direction:
single agent + memory + skill learning

🧠 My honest take (important)
Hermes is:

✔️ Closer to real “AI teammate”
✔️ Has actual learning loop (skills)
✔️ Better memory design than Paperclip

But:

⚠️ Less structured for enterprise workflows
⚠️ Not a company simulation like Paperclip

🔥 Final comparison (very important)
Feature	Paperclip	Hermes
Memory	Task + session	Skill-based learning
Self-improvement	❌ limited	✅ strong
Architecture	multi-agent org	single evolving agent
Use case	automation systems	personal AI teammate
Maturity	orchestration focused	memory focused
👍 Bottom line
👉 Hermes Agent is one of the first real attempts at a self-improving AI system

It achieves this by:

persistent memory

skill creation

reuse of past solutions

👉 Not perfect yet, but very important direction

If you want, I can:

Compare Hermes vs LangGraph vs Paperclip (deep architecture)

Show how to build Hermes-like memory in Rust

Design your own self-improving agent system

Just tell me 👍


If I want to have paper clip as company and individual agents like employees using herms what it will achieve 

This is actually a very powerful idea — and you’re thinking exactly like someone designing next-gen AI systems 👀

Let’s break it down clearly.

🧠 Your idea (reframed)
👉 Use Paperclip as:

🏢 Company / management layer

👉 Use Hermes Agent as:

👨‍💻 Individual employees (smart, learning agents)

🚀 What this combination achieves
1. 🏢 Structure + 🧠 Intelligence
Without Hermes (Paperclip alone):
Agents follow instructions

Limited memory

No real learning

With Hermes inside:
👉 Each “employee”:

Remembers past work

Learns skills

Improves over time

💡 Result:

You move from “automation system” → adaptive AI company

2. 🧠 Real learning workforce
Paperclip:

assigns tasks

Hermes:

gets better at those tasks over time

Example:

Week 1:
Agent struggles to build your candle e-commerce site

Week 3:
Same agent:

reuses past deployment skills

writes better code

avoids previous mistakes

👉 This is true compounding intelligence

3. 🔁 Knowledge compounding (very powerful)
Each Hermes agent builds:

skill documents

reusable solutions

Now imagine:

👉 Multiple agents doing this across company

💥 Result:

Marketing agent learns campaigns

Dev agent learns deployment

Finance agent learns pricing

👉 Your “company brain” keeps growing

4. 👥 Specialization (like real employees)
You can assign:

Role	Hermes Agent learns
Developer	Rust, APIs, bugs
Marketer	ads, SEO
Designer	UI patterns
👉 Over time:

Developer agent becomes really good at coding

Marketing agent becomes really good at campaigns

💡 This is something Paperclip alone cannot do

5. 🔄 Better decision-making at company level
Paperclip CEO agent:

gets input from Hermes agents

But now those agents:

are not “fresh LLMs”

are experienced agents

👉 So decisions improve over time

6. ⚡ Reduced cost + better efficiency
Because Hermes:

reuses skills

avoids rethinking

👉 You save:

tokens

time

retries

7. 🧩 Real autonomous startup (closest thing yet)
This combo gives you:

👉 Paperclip = org structure
👉 Hermes = evolving intelligence

💡 Together:

“Self-improving AI company”

🧠 Architecture (this is important)
Here’s how you’d actually design it:

Your App / UI
      ↓
Paperclip (Company Layer)
      ↓
Task Assignment
      ↓
Hermes Agents (Employees)
      ↓
Memory + Skills (local per agent)
      ↓
Results → Paperclip → Dashboard
⚠️ Challenges (important reality check)
1. 🧠 Memory fragmentation
Each Hermes agent:

has its own memory

👉 Problem:

Knowledge is siloed

💡 Fix:

Add shared memory layer (vector DB / knowledge base)

2. 🔌 Integration complexity
Paperclip expects:

stateless / simple agents

Hermes is:

stateful, long-running

👉 You’ll need:

adapter layer (very important)

3. 🧑‍⚖️ Control problem
Self-improving agents can:

drift

learn wrong patterns

👉 You need:

evaluation layer

constraints

4. 💸 Resource usage
Hermes agents:

store memory

run continuously

👉 Scaling many = heavy infra

🔥 What you actually build (very advanced insight)
If you implement this properly, you’re building:

🧠 AI Operating System for Companies

This is beyond:

ChatGPT

simple agents

workflows

💡 What YOU specifically can build (tailored to you)
Given your interests:

👉 You could build:

🕯️ AI Candle Business System
CEO agent → decides products

Hermes Dev → builds shop

Hermes Marketing → runs ads

Hermes Ops → manages inventory

👉 Over time:

system learns what sells

improves designs

optimizes pricing

🧠 Next-level idea (very important)
To make this REALLY powerful:

👉 Add shared company memory

So:

Hermes learns individually

Paperclip stores shared knowledge

💥 This creates:

“Collective intelligence”

👍 Final verdict
Combining Paperclip + Hermes gives you:

✅ Structure + autonomy
✅ Coordination + learning
✅ Tasks + skill accumulation

👉 Result:

A self-improving AI company (early version)

🚀 My honest take
This is:

🔥 One of the most powerful architectures you can build right now
⚠️ But still experimental and requires engineering effort

If you want, I can:

Design full system architecture (production-level)

Show how to connect Hermes → Paperclip via API

Help you implement this in Rust (very relevant for you)

Just tell me 👍


Give me a very detailed requirement for above integration I want to have my own repo where I build all integration layer and deop herms and paperclip in folder and they are connected with all proposals you made be as detailed as possible 


Thought for 18s
Yes. Below is a detailed requirements specification for building your own integration repo where:

Paperclip is the company/orchestration layer

Hermes agents are the individual employee runtimes

both run in sibling folders inside one parent repository

your custom integration layer connects them

you add the proposals I suggested earlier: adapter layer, shared company memory, governance, evaluation, and a unified control plane

This design fits the current public positioning of the two projects: Paperclip is a Node.js server and React UI for orchestrating teams of agents through heartbeats, org charts, budgets, governance, and auditability; Hermes is a self-improving agent with persistent memory, skills, messaging gateway, cron scheduling, and isolated subagents. 

1. Project goal
Build a monorepo-style supervisor repository that can deploy and operate a hybrid AI company with:

Paperclip managing companies, goals, roles, budgets, heartbeats, approvals, and dashboards

Hermes instances acting as specialized workers such as CEO assistant, engineer, marketer, researcher, and operations agent

a custom integration service translating Paperclip’s company/task model into Hermes job execution

a shared memory and governance layer that prevents Hermes workers from becoming isolated knowledge silos

a repeatable local and server deployment model

The main business outcome is to turn Paperclip from “bring your own agent” orchestration into a system where the agents are not disposable stateless workers, but persistent employee-like runtimes that accumulate procedural knowledge over time. Paperclip explicitly supports “bring your own agent” and heartbeat-based coordination, while Hermes explicitly emphasizes a built-in learning loop, persistent memory, skills, gateway access, and subagents. 

2. High-level architecture
2.1 Target architecture
your-company-ai/
├─ paperclip/                  # git submodule or vendored clone
├─ hermes-agent/               # git submodule or vendored clone
├─ integration/                # your custom bridge service
├─ company-memory/             # shared company knowledge services
├─ infra/                      # docker compose, k8s, scripts, env templates
├─ docs/                       # architecture, ADRs, runbooks
├─ tests/                      # e2e and contract tests
└─ Makefile / task runner
2.2 Runtime topology
Paperclip UI + Server
        │
        │ company goals / agent registry / tasks / heartbeats
        ▼
Integration Layer
        │
        ├── Task Adapter
        ├── Identity Mapper
        ├── Policy Engine
        ├── Memory Broker
        ├── Results Translator
        └── Observability Exporter
        │
        ▼
Hermes Worker Pool
        ├── engineer-hermes-01
        ├── marketer-hermes-01
        ├── research-hermes-01
        ├── ops-hermes-01
        └── executive-hermes-01
        │
        ├── Local Hermes memory
        ├── Hermes skills
        ├── Gateway / cron / tools
        └── Optional Hermes subagents
        │
        ▼
Shared Company Memory + Artifact Stores
        ├── vector / FTS / metadata index
        ├── skill registry
        ├── document store
        ├── event log
        └── evaluation store
3. Core design principles
3.1 Separation of responsibilities
Paperclip remains the source of truth for company orchestration:

company structure

mission and goals

role hierarchy

approvals and governance

budget limits

dashboards and audit trail

This maps directly to the Paperclip README claims around org charts, goal alignment, budgets, governance, heartbeats, and traced decisions. 

Hermes remains the source of truth for individual agent cognition and skills:

persistent memory

self-improving skills

user and environment model

tool execution

scheduled automation

cross-platform interaction

That aligns with Hermes’s README description of persistent memory, skills from experience, self-improvement during use, session search, gateway platforms, cron scheduling, and subagents. 

Your integration repo owns the translation and control plane between them.

3.2 Loose coupling
Do not fork both projects heavily at first. Prefer:

submodules or pinned clones

environment-based integration

wrappers and sidecars

API adapters

filesystem or message-queue contracts only where needed

3.3 Incremental maturity
Phase the build:

Phase 1: one Paperclip company + one Hermes employee

Phase 2: multiple Hermes employees with role isolation

Phase 3: shared company memory and evaluations

Phase 4: production hardening, multi-company, HA deployment

4. Required capabilities
4.1 Company orchestration capability
The system must allow you to:

create a company in Paperclip

define company goals and subgoals

define roles like CEO, CTO, Engineer, Marketing Lead

bind each Paperclip agent role to a Hermes runtime profile

trigger heartbeat-driven work cycles

approve or reject actions at defined governance checkpoints

see status, cost, and logs in Paperclip

This is grounded in Paperclip’s stated orchestration model and heartbeat/budget/audit features. 

4.2 Persistent employee capability
Each Hermes-backed employee must:

persist its own memory between jobs

maintain role-specific skill growth

keep a role/persona file

have a workspace

recall prior relevant work

optionally spawn subagents for parallel internal execution

optionally use Hermes scheduling and gateway interfaces for auxiliary workflows

Hermes publicly documents persistent memory, skills, user profile files, CLI/gateway interfaces, and subagent parallelization. 

4.3 Shared company memory capability
Because Hermes memories are naturally local to each agent, your integration layer must add a company-wide memory service so that one worker’s important learning can become reusable organizational knowledge. Hermes documents local memories and skills, but not a company-native orchestration memory like Paperclip would need. The shared memory is therefore an integration requirement, not a native guarantee from either repo. Hermes’s local memory and skills locations are described in its README, which supports this design choice. 

Required shared memory categories:

approved reusable skills

project summaries

architecture decisions

business rules

customer facts

market research findings

coding standards

postmortems

failed attempts and anti-patterns

4.4 Governance capability
The system must distinguish:

what Hermes may do automatically

what must be reviewed by Paperclip governance or a human

what is blocked entirely

Governance checkpoints should include:

spending above threshold

external side effects

code merge/publish

infrastructure changes

customer-facing messaging

deletion of data

model changes

skill promotion to company-wide use

5. Detailed functional requirements
5.1 Repository structure requirements
Your repo must support both development and deployment.

Mandatory layout
your-company-ai/
  paperclip/
  hermes-agent/
  integration/
    services/
      paperclip-adapter/
      hermes-runner/
      memory-broker/
      policy-engine/
      eval-engine/
      event-router/
    libs/
      contracts/
      telemetry/
      auth/
      prompts/
  company-memory/
    skill-registry/
    embeddings/
    fts/
    document-store/
  infra/
    compose/
    k8s/
    nginx/
    secrets/
    scripts/
  docs/
    architecture/
    decisions/
    operations/
    api/
  tests/
    unit/
    contract/
    integration/
    e2e/
Repo management requirements
Must pin Paperclip and Hermes to known commits or tags.

Must support updating either dependency independently.

Must include an ADR directory for design decisions.

Must include .env.example files for every service.

Must include a one-command local bootstrap script.

5.2 Deployment requirements
Local development deployment
Must support:

Docker Compose based startup

hot reload for integration services

local Paperclip

local Hermes runtime

local Postgres

local Redis or queue if used

local object store or filesystem artifact store

Server deployment
Must support:

Linux VM deployment

separate persistent volumes

restart-safe Hermes memory directories

restart-safe Paperclip DB and file storage

TLS termination

backup and restore

Isolation model
Hermes workers must not all share the same home directory. Each role needs:

isolated memory

isolated skill folder

isolated workspace

isolated allowlist and tool permissions

This follows from Hermes storing memories, skills, config, and workspace instructions in home-scoped paths. 

6. Integration layer requirements
This is the most important part.

6.1 Paperclip adapter service
Purpose: translate Paperclip’s orchestration model into job envelopes for Hermes.

Must do
register Hermes-backed workers with Paperclip

receive or poll heartbeat/task assignments

map Paperclip task metadata into Hermes prompts/context files

start or wake the appropriate Hermes worker

collect Hermes outputs

transform outputs back into Paperclip-readable task updates

publish status, artifacts, costs, and exceptions

Inputs
Paperclip company ID

task/issue ID

role/agent ID

heartbeat event

budget context

approvals context

parent/goal context

Outputs
Hermes job request

Hermes execution mode

result bundle

status transitions

governance event requests

6.2 Hermes runner service
Purpose: provide a controlled execution wrapper around Hermes.

Must do
launch Hermes per role profile

inject task context safely

decide whether to resume an existing conversation/session or start a new one

pass workspace target and context files

collect logs, stdout/stderr, tool traces, artifacts, and skill delta information

enforce timeout, cancellation, retries, and policy constraints

Execution modes
interactive-run emulation

headless task run

scheduled auxiliary job

delegated subagent run

maintenance run for memory compression or skill cleanup

6.3 Memory broker service
Purpose: connect local Hermes memory with shared company memory.

Must do
ingest Hermes-produced outputs, summaries, and skills

classify them as personal-to-agent or promotable-to-company

create embeddings and metadata

store searchable summaries

expose retrieval APIs

supply compact context packets for future Paperclip jobs

Required memory classes
Private role memory
Stays with that employee only.

Team memory
Shared within a function, like engineering or marketing.

Company memory
Shared across all workers after approval.

Sensitive/confidential memory
Encrypted, access-controlled, auditable.

6.4 Policy engine
Purpose: make agent autonomy safe and predictable.

Must do
define allowed tools per role

set cost ceilings

restrict side-effecting actions

require approval for risky actions

validate task scope

reject prompt injection from external artifacts

decide whether a Hermes-generated skill can be promoted

6.5 Evaluation engine
Purpose: stop “self-improving” from becoming “self-corrupting.”

Must do
score task results

compare with acceptance criteria

check regression against previous runs

evaluate promoted skills before company-wide activation

maintain pass/fail history per role and skill

expose metrics for Paperclip dashboards

7. Task lifecycle requirements
7.1 End-to-end task flow
The desired lifecycle should be:

A goal or task is created in Paperclip.

Paperclip assigns it to a role.

Integration resolves that role to a Hermes worker profile.

Paperclip context is transformed into a Hermes job packet.

Hermes resumes or starts execution.

Hermes uses its local memory, skills, and tools.

Hermes may create artifacts, summaries, or candidate skills.

Integration captures outputs.

Policy engine decides:

auto-complete

request approval

escalate

reject

Paperclip is updated with:

task status

summary

cost

evidence

links to artifacts

Memory broker ingests approved knowledge.

Evaluation engine scores the run.

Important learnings may become company memory or promoted reusable skill.

7.2 Task packet schema
You should define a canonical internal schema like:

{
  "job_id": "uuid",
  "paperclip_company_id": "string",
  "paperclip_agent_id": "string",
  "paperclip_task_id": "string",
  "employee_role": "engineer",
  "employee_instance_id": "engineer-hermes-01",
  "goal_context": {
    "company_goal": "string",
    "project_goal": "string",
    "task_goal": "string"
  },
  "constraints": {
    "budget_limit_usd": 5.0,
    "time_limit_seconds": 1800,
    "approval_mode": "required_for_external_side_effects"
  },
  "memory_context": {
    "private_memory_refs": [],
    "team_memory_refs": [],
    "company_memory_refs": []
  },
  "workspace": {
    "path": "/workspaces/project-x",
    "branch": "feature/agent-task-123"
  },
  "requested_outputs": [
    "summary",
    "artifact_links",
    "status",
    "cost_breakdown",
    "candidate_skills"
  ]
}
8. Role model requirements
8.1 Role templates
You need role templates that bind:

Paperclip organizational role

Hermes personality/profile

toolset

workspace root

skill domains

autonomy level

escalation targets

memory permissions

Example roles
CEO / executive

high-level planning

low direct tool privileges

approval rights

reads broad company memory

cannot write deployment artifacts directly

CTO / technical lead

architecture planning

code review

may access engineering team memory

limited deploy approval

Engineer

code changes

test execution

branch-level tool access

reads engineering memory and task-specific company memory

Marketer

campaign planning

content drafting

no infra access

own skill lane

Researcher

data gathering and synthesis

no production-write actions

8.2 Worker identity mapping
You need a stable mapping table:

Paperclip Agent ID -> Hermes Worker Profile -> Filesystem Home -> Tool Policy -> Memory Scope
This lets the same “employee” persist over time rather than being re-created as a fresh runtime each task.

9. Memory requirements
9.1 Local Hermes memory
Each employee must retain:

session continuity

role instructions

local skills

user/team interaction context

prior task summaries

Hermes explicitly describes memories, user files, skills, and session search/recall. 

9.2 Shared company memory
Your integration layer must add:

Storage backends
relational metadata DB

vector index or semantic index

FTS index for exact recall

object store for raw artifacts

Index fields
memory_id

source_agent

source_task

company_id

team_scope

created_at

memory_type

confidentiality

tags

embedding pointer

validation status

quality score

superseded_by

Memory ingestion pipeline
collect Hermes outputs

extract candidate knowledge units

classify

deduplicate

summarize

embed/index

apply approval workflow

publish availability

9.3 Skill promotion pipeline
Hermes can create and improve skills; your integration must decide which of those remain local and which become official company skills. Hermes’s public README explicitly says it creates skills from experience and improves them during use. 

Promotion stages
draft

evaluated

approved

published

deprecated

archived

Promotion criteria
repeated success across tasks

clear domain applicability

no policy violations

no confidential leakage

measurable performance gain

10. Tooling and permissions requirements
10.1 Tool isolation
Each Hermes worker must have:

role-specific tool allowlist

sandbox or limited filesystem scope

command approval rules

network policy restrictions where possible

Hermes documentation highlights security, command approval, and container isolation as first-class topics. 

10.2 Workspace management
Each task should execute in a controlled workspace:

per-project root

optional per-task branch or temp clone

artifact upload directory

read/write boundaries

10.3 External platform gateways
Hermes supports messaging gateways and cron scheduling; your integration should treat those as optional extensions, not the core execution path. They are useful for alerts, approvals, summaries, and operator chat, but should not be the only control path. Hermes documents gateway platforms and built-in cron. 

Use cases:

Telegram/Slack approval requests

daily executive summary

nightly knowledge consolidation

weekly performance audit

11. API requirements
11.1 Internal integration APIs
You should define your own stable APIs even if Paperclip/Hermes internals evolve.

Recommended services
POST /jobs
Create a Hermes execution request from a Paperclip task.

POST /jobs/{id}/cancel
Cancel or interrupt a running Hermes job.

GET /jobs/{id}
Execution status.

POST /results
Submit Hermes result bundle.

POST /memory/ingest
Ingest approved memory items.

POST /skills/promote
Promote a local Hermes skill to shared catalog.

GET /employees
List mapped Hermes workers.

POST /employees/{id}/heartbeat
Wake or schedule a worker.

POST /policy/evaluate
Check whether an intended action is allowed.

11.2 Event contracts
Use an internal event bus with events like:

paperclip.task.assigned

paperclip.task.updated

paperclip.approval.required

hermes.job.started

hermes.job.completed

hermes.job.failed

memory.item.ingested

skill.candidate.created

skill.promoted

policy.violation.detected

12. Data model requirements
12.1 Core entities
You need at minimum:

Company
id

name

Paperclip company reference

policy profile

Employee
id

Paperclip agent reference

Hermes profile name

role

status

home directory

current model

tool policy set

Task binding
Paperclip task reference

assigned employee

execution state

budget cap

workspace

result bundle reference

Memory item
content hash

summary

source refs

scope

quality score

approval state

Skill asset
name

owner employee

company applicability

version

evaluation metrics

publication state

Evaluation record
job id

criteria

scores

reviewer type

decision

13. Non-functional requirements
13.1 Reliability
all job state must survive service restarts

Hermes worker identities must be persistent

task results must be idempotently written back to Paperclip

no duplicate completion events

13.2 Performance
task dispatch latency under 5 seconds locally

summary result within first partial update under 30 seconds for simple tasks

retrieval of top company memories under 500 ms for normal load

13.3 Scalability
support at least 10 concurrent Hermes workers in v1

support horizontal scaling of integration APIs

support one company initially, multi-company later

Paperclip advertises multi-company, but I would treat that as a later integration phase unless you need it immediately. 

13.4 Security
secret storage outside repo

role-based access to memory scopes

encrypted confidential memory

audit log for memory promotion and policy overrides

no direct access from all roles to all workspaces

13.5 Observability
structured logs

trace IDs across Paperclip task -> integration job -> Hermes run

cost attribution per role and task

memory ingestion metrics

skill promotion metrics

evaluation regression dashboards

14. Governance requirements
14.1 Approval classes
Class A: fully autonomous
Examples:

reading code

drafting internal notes

summarizing docs

preparing plans

Class B: soft approval
Examples:

opening PR drafts

generating customer-facing content drafts

promoting a skill to team memory

Class C: hard approval
Examples:

production deploy

spending money

sending external email/messages

deleting data

changing model or policy baseline

publishing official company memory

14.2 Human override
Must support:

pause employee

revoke a skill

disable tool access

mark memory as toxic/stale

force rerun task with different model

reassign task to another worker

15. Evaluation requirements
This is critical because “self-improving” can drift.

15.1 Task success evaluation
For each completed task record:

acceptance criteria met or not

quality score

latency

cost

retries

policy incidents

human correction needed

15.2 Skill evaluation
Before promotion:

test on benchmark tasks

compare against no-skill baseline

ensure no hallucinated steps

ensure no secrets or unsafe instructions

15.3 Memory quality evaluation
Check:

factuality

scope

duplication

sensitivity

usefulness

freshness

16. Suggested tech stack for the integration repo
This part is a design recommendation, not something either upstream project mandates.

Option A: TypeScript integration stack
Best if you want smoother Paperclip alignment.

TypeScript / Node.js

Fastify or NestJS

Postgres

Redis / NATS / BullMQ

pgvector or OpenSearch

S3-compatible object store

OpenTelemetry

Docker Compose + Kubernetes later

Option B: Rust integration stack
Best if you want strong systems control and it matches your interests.

Rust + Axum

PostgreSQL

NATS / Redis streams / RabbitMQ

Qdrant or pgvector

MinIO

OpenTelemetry

Tokio workers

tonic/gRPC internally if desired

For you, I would choose:

Rust for the integration core

simple HTTP adapters around Hermes/Paperclip

Postgres + pgvector or Qdrant

MinIO for artifacts

That gives you a strong long-term platform while leaving Paperclip and Hermes mostly unmodified.

17. Local development requirements
You asked to keep Paperclip and Hermes “in folder” and connect them there. Use this approach:

17.1 Monorepo bootstrap
Provide:

make bootstrap

make up

make down

make logs

make test

make seed-company

17.2 Docker Compose services
At minimum:

paperclip-server

paperclip-ui

paperclip-db

hermes-engineer

hermes-marketer

hermes-exec

integration-api

memory-db

vector-db

minio

redis or nats

17.3 Volume requirements
Persistent named volumes for:

paperclip db

paperclip file storage

hermes employee homes

shared memory db

object artifacts

18. Testing requirements
18.1 Unit tests
policy decisions

mapping logic

packet builders

memory classifiers

skill promotion filters

18.2 Contract tests
Paperclip adapter request/response compatibility

Hermes runner compatibility

memory broker schema stability

18.3 Integration tests
Paperclip task to Hermes completion

approval-required flow

restart and resume flow

shared memory retrieval after promotion

18.4 End-to-end tests
Scenario examples:

“Engineer completes coding task and writes summary back”

“Marketer creates campaign draft requiring approval”

“Hermes-generated skill gets evaluated then promoted”

“Company memory helps a second employee solve similar task faster”

19. Documentation requirements
You said “very detailed,” so the repo must include docs from day one.

Must-have docs
system architecture overview

local setup guide

deployment guide

secrets guide

role template guide

task lifecycle guide

memory model guide

governance guide

troubleshooting guide

upgrade guide for Paperclip and Hermes subrepos

Must-have diagrams
component diagram

sequence diagram for task execution

memory flow diagram

approval flow diagram

deployment topology diagram

20. MVP scope
To avoid overbuilding, your first usable milestone should be:

one Paperclip company

three Hermes workers: executive, engineer, researcher

one integration API

one shared company memory DB

one policy engine with simple allow/approval rules

one evaluation pipeline for task completion

local Docker Compose deployment

MVP success criteria
Paperclip can assign a task to a Hermes employee

Hermes can complete it and return result

local memory persists across reruns

approved learnings can be stored in shared company memory

a later task can retrieve that company memory

risky actions require approval

21. Phase roadmap
Phase 1: basic bridge
Paperclip task -> Hermes execution

result writeback

persistent worker identities

Phase 2: memory and skills
shared memory

skill candidate extraction

evaluation and promotion flow

Phase 3: governance and dashboards
policy engine

approval workflows

metrics and traces

Phase 4: production readiness
HA deployment

backups

multi-company isolation

stronger security boundaries

22. Biggest risks
Memory contamination
A weak promotion process can turn one bad Hermes habit into company-wide knowledge.

Role drift
An engineer worker may slowly accumulate planning behavior that belongs to the CTO unless role prompts and permissions are strict.

Silent tool overreach
Hermes is powerful; if you do not isolate tool permissions, an “employee” can act outside intended boundaries. Hermes explicitly highlights security and command approval, which is a clue to treat this seriously. 

Tight-coupling to upstream internals
If you bind directly to unstable internals, every upstream update will hurt. Keep your own internal contracts stable.

23. Best implementation decision for your case
My strongest recommendation is this:

keep Paperclip and Hermes as pinned submodules

build the integration layer in Rust

treat Hermes workers as long-lived employee containers

store company memory outside Hermes

use Paperclip only as orchestration and governance source

require evaluation before skill promotion

start with 3 roles, not 10

That gives you the clearest, safest path to a real hybrid AI-company system.

24. Final deliverables checklist
Your repo should ultimately produce:

a runnable monorepo with Paperclip and Hermes folders

Docker Compose stack

integration API

worker manager

memory broker

policy engine

evaluation engine

shared company memory store

seeded example company with 3 employees

end-to-end tests

architecture docs

operational runbooks

If you want, I can turn this into a proper engineering spec document with:

folder tree

Docker Compose draft

Rust service breakdown

DB schema

API contract examples

phased task list for implementation


Find how I can run herms from code


Thought for 53s
Yes — today the reliable way to run Hermes from your own code is to spawn its CLI as a subprocess, not to call a stable public SDK/API.

Why I’m saying that:

Hermes documents two main entry points: the interactive CLI and the messaging gateway. The CLI docs show non-interactive execution with hermes chat -q "...", and the gateway docs show hermes gateway for bot-style access. 

The maintainers also have an open feature request for an RPC mode for programmatic integration, and that issue explicitly says Hermes currently runs in CLI mode and Gateway mode, with no external programmatic way yet to start sessions, send messages, or observe state. 

So for your integration repo, I’d use this approach:

Best option right now: subprocess wrapper
Hermes supports a single-query non-interactive mode:

hermes chat -q "Review this repository and summarize risks"
That is the cleanest contract to automate from your code today. The same docs also show model/provider/toolset flags, so you can control execution from the command line, for example with --model, --provider, --toolsets, and -s for skills. 

Python example
import subprocess
import json

def run_hermes(prompt: str) -> str:
    result = subprocess.run(
        [
            "hermes",
            "chat",
            "-q",
            prompt,
            "--toolsets",
            "web,terminal,skills",
        ],
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout

output = run_hermes("Explain the current project structure")
print(output)
Node.js example
const { spawn } = require("child_process");

function runHermes(prompt) {
  return new Promise((resolve, reject) => {
    const child = spawn("hermes", [
      "chat",
      "-q",
      prompt,
      "--toolsets",
      "web,terminal,skills"
    ]);

    let stdout = "";
    let stderr = "";

    child.stdout.on("data", (data) => {
      stdout += data.toString();
    });

    child.stderr.on("data", (data) => {
      stderr += data.toString();
    });

    child.on("close", (code) => {
      if (code === 0) resolve(stdout);
      else reject(new Error(stderr || `Hermes exited with code ${code}`));
    });
  });
}

runHermes("Summarize this codebase")
  .then(console.log)
  .catch(console.error);
Second option: gateway wrapper
If you want Hermes to behave more like a long-running service, you can run the gateway in the foreground with hermes gateway, or install/start it as a service with hermes gateway install, start, stop, restart, and status. That gives you a persistent bot-style process, but it is designed around messaging platforms rather than a clean local RPC API. 

This is useful if your integration layer wants to talk to Hermes through:

Telegram

Discord

Slack

WhatsApp

Signal

Email

Home Assistant/webhook-style integrations depending on platform setup. 

Third option: import internals, but I would not build on that yet
Hermes’s architecture docs show internal modules like:

run_agent.py for the AIAgent core loop

cli.py

gateway/

hermes_state.py

batch_runner.py 

And the repo packaging exposes console scripts:

hermes = hermes_cli.main:main

hermes-agent = run_agent:main 

So yes, you can explore importing internal Python modules from the repo. But I would treat that as unstable internal API, because the maintainers themselves are still discussing a future RPC/SDK layer rather than documenting a stable embedded interface. 

What I recommend for your Paperclip integration
For the system you described earlier, use this pattern:

Paperclip task
   -> your integration service
   -> spawn Hermes with `hermes chat -q ...`
   -> collect stdout/stderr/artifacts
   -> write results back to Paperclip
That gives you:

a simple integration boundary,

isolated Hermes worker homes,

easy retries/timeouts,

no dependence on unstable internal Python objects. 

Also note that Hermes stores config and persistent state in ~/.hermes/, including config.yaml, .env, SOUL.md, memories/, skills/, and cron/. For “employee-style” workers, each worker should therefore get its own home/config directory or isolated environment. 

Bottom line
Right now:

use hermes chat -q ... from code for job execution, 

use hermes gateway only if you want a messaging-driven persistent bot, 

do not assume a stable official SDK/RPC API exists yet. The open RPC issue says that’s still a proposed feature. 

I can turn this into a concrete Rust adapter spec next, with process management, timeouts, per-worker home dirs, and result parsing.


Read this if we can use this on place of paper clip do deep analysis https://github.com/bytedance/deer-flow


Thought for 1m 0s
I dug into DeerFlow 2.0, and the answer is:

Yes, you can use DeerFlow in place of Paperclip for some parts of your design, but not as a full drop-in replacement if your main goal is “AI company management.” DeerFlow is much closer to a super-agent runtime/harness with subagents, tools, memory, sandboxes, and APIs, while Paperclip is much closer to a company orchestration/governance layer with org charts, budgets, approval gates, task routing, and board-style control. 

My strongest conclusion is this:

DeerFlow can replace Paperclip only if you are willing to replace the “company layer” yourself inside your own integration repo. If you want out-of-the-box company concepts like roles reporting to managers, budget pauses, approval queues, and agent lifecycle governance, Paperclip still fits that job better. DeerFlow gives you a more programmable and powerful runtime, but not the same management model. 

What DeerFlow actually is
DeerFlow describes itself as an open-source long-horizon super-agent harness that researches, codes, and creates using subagents, memory, sandboxed execution, skills, and message gateway support. The backend is built around a LangGraph server for agent runtime and a FastAPI Gateway API for management endpoints, with a frontend behind a unified Nginx proxy. 

That matters because DeerFlow is not just “one chat agent.” It has:

a lead agent runtime,

per-thread workspaces,

file uploads and artifacts,

sandbox execution,

async memory extraction,

subagent delegation,

skills and MCP integration,

SSE streaming,

and even an embedded Python client that can call the same capabilities in-process without running the full HTTP stack. 

That embedded Python client is a very big deal for your use case, because it means DeerFlow is easier to integrate into your own custom repo than Paperclip in one important way: DeerFlow already exposes a more direct programmatic surface for execution. The README shows DeerFlowClient().chat(...), .stream(...), .list_models(), .list_skills(), .update_skill(...), and .upload_files(...), with CI conformance against the Gateway schemas. 

Where DeerFlow is stronger than Paperclip
For the runtime layer, DeerFlow is stronger.

It has a single unified agent runtime that already includes skills, subagents, memory, sandbox, file system, and tool orchestration. The lead agent can spawn subagents with isolated scoped contexts, and the backend documents concurrent subagent execution, status tracking, and SSE events. It also supports file operations, bash execution, web search/fetch, MCP servers, Python functions, and generated artifacts. 

It also has a more mature-looking execution environment story than Paperclip for hands-on agent work. DeerFlow’s tasks run in isolated environments with uploads, workspace, and outputs; it explicitly describes sandboxed command execution and even a Kubernetes sandbox provisioner that creates and destroys per-task Pods through a REST API. 

For custom integration, DeerFlow also looks friendlier because it offers:

HTTP endpoints for models, skills, uploads, artifacts, and thread cleanup,

LangGraph endpoints for agent interactions, threads, and streaming,

and the embedded Python client for direct in-process use. 

So if your goal is:
“Build my own orchestration repo and I want a powerful programmable agent backend I can control,”
then DeerFlow is a very serious candidate. 

Where Paperclip is stronger than DeerFlow
Paperclip is stronger at the company operating system layer.

Paperclip’s README and docs explicitly describe:

org charts and reporting lines,

goal alignment across the company,

heartbeats on a schedule,

monthly budgets per agent,

approval gates,

board operator powers,

agent lifecycle control like pause/resume/terminate,

task/ticket-based tracking,

multi-company isolation,

and traced decisions with an audit log. 

When I checked DeerFlow’s README and backend architecture for comparable concepts, I did not find documented equivalents for budgets, governance, org charts, approvals, or multi-company management. The repo talks extensively about runtime concerns, threads, skills, sandboxing, subagents, and memory, but not about board-style control, cost ceilings, agent hiring flows, or org hierarchy. 

So if your architecture vision is still:

“A company with CEO, CTO, engineers, marketers, approvals, budgets, and governance”

then DeerFlow does not replace Paperclip cleanly. It replaces more of the worker runtime than the company control plane. 

Can DeerFlow replace both Paperclip and Hermes?
Partly, yes. Fully, no. DeerFlow overlaps with Hermes much more than it overlaps with Paperclip. DeerFlow already has persistent memory, long-running threads, subagents, skills, and a programmable runtime. It even says it builds persistent memory across sessions from profile, preferences, and accumulated knowledge, stored locally under your control. 

That means if you use DeerFlow, you may not need Hermes for the basic “smart employee runtime” layer. DeerFlow already gives you:

memory,

tool use,

subagents,

file workspaces,

uploads,

artifacts,

and direct integration APIs. 

But Hermes still has a more explicit identity around self-improvement through skills and personal persistent agent behavior, while DeerFlow’s documented memory looks more like persistent user/context memory plus runtime skills, not a fully spelled-out employee-by-employee organizational memory model. Based on what DeerFlow currently documents publicly, I would treat it as a strong super-agent harness, not a complete substitute for both a company manager and a learning employee platform. 

The most important architectural insight
If you replace Paperclip with DeerFlow, your architecture changes shape.

With Paperclip + Hermes, the clean mental model is:

Paperclip = company manager

Hermes = employee runtime

With DeerFlow, the likely model becomes:

Your own integration repo = company manager

DeerFlow = agent runtime/harness

optional Hermes = specialized employee runtime only if you still want Hermes-specific behavior

That is because DeerFlow already includes the runtime things, but your repo would still need to add:

org hierarchy,

task assignment rules,

approval queues,

budget enforcement,

role lifecycle,

shared company memory policy,

evaluation and promotion of reusable skills,

and governance dashboards. 

So DeerFlow can absolutely be the engine, but you would be building your own Paperclip-like management layer around it. 

Deep replacement analysis by capability
1. Agent execution
DeerFlow is a strong replacement. It has a lead agent, subagents, tools, thread state, SSE streaming, and sandboxed workspaces. In this area, it may even be a better starting point than Paperclip, because Paperclip expects you to bring your own agent runtime. 

2. Programmatic integration
DeerFlow is stronger. The embedded Python client and REST/Gateway surfaces make it easier to embed in your own repo. Paperclip is more of an orchestration product around external agents, whereas DeerFlow is directly exposing runtime capabilities. 

3. Memory
DeerFlow has long-term memory across sessions and local storage under user control, plus middleware that extracts memory asynchronously and injects top facts/context into prompts. That is useful, but it is not the same thing as company-wide governance memory or cost-aware org memory. Paperclip’s strength here is not “better memory runtime,” but the management context around tasks, goals, and company structure. 

4. Multi-agent decomposition
DeerFlow is strong. It has subagents with isolated contexts, parallel execution, and result synthesis. If your goal is complex task execution, that is highly relevant. But these are task-level subagents, not necessarily a persistent org chart of named employees with reporting lines and budgets. 

5. Governance and approvals
Paperclip is clearly stronger. Its docs explicitly describe approval queues, hire approvals, CEO strategy approvals, pause/resume/terminate, board override powers, and budget pauses. DeerFlow’s public docs I reviewed do not document an equivalent governance layer. 

6. Budgeting and cost control
Paperclip is clearly stronger. Its README explicitly mentions monthly budgets per agent and automatic stopping at limits. I did not find equivalent budget constructs in the DeerFlow docs I reviewed. 

7. Company structure
Paperclip is clearly stronger. It documents roles, reporting lines, managers, lifecycle states, and multi-company isolation. DeerFlow appears thread- and runtime-centric, not company-centric. 

My final verdict
For your exact vision, I would not say “replace Paperclip with DeerFlow” in a simple one-for-one way.

I would say one of these three options is best:

Option A — Keep Paperclip, add DeerFlow instead of Hermes for execution.
This is the safest if you want company structure plus a stronger programmable runtime. Paperclip handles org/governance/budgets, while DeerFlow handles actual work execution. 

Option B — Use DeerFlow as the main runtime and build your own Paperclip-like control plane.
This is best if you want maximum ownership and are ready to implement company logic yourself. DeerFlow gives you strong foundations for the execution side. 

Option C — Replace both and use DeerFlow-only.
I would only do this if your goal is no longer “AI company with governance,” but rather “powerful long-horizon super-agent platform.” DeerFlow looks good for that, but you would be giving up the explicit company-management features Paperclip already has. 

My recommendation for you
For your repo, the best architecture is probably:

DeerFlow as execution runtime

your own Rust integration/control plane as company layer

optional Hermes only for roles where you specifically want Hermes-style personal skill/memory behavior

That way you get:

real programmatic control through DeerFlow client/API,

subagents and sandboxes,

skills and persistent memory,

and your own clean business layer for budgets, approvals, org chart, and evaluation. 

If you want, I can turn this into a replacement architecture spec: “DeerFlow instead of Paperclip,” with exact services, folder structure, APIs, and data models.




