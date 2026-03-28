<!--
Sync Impact Report
- Version change: (template) → 1.0.0
- Principles: Initial ratification — Code Quality; Testing Standards; User Experience
  Consistency; Performance & Efficiency
- Added sections: Quality Gates & Review Expectations; Specification & Artifact Alignment
- Removed sections: None (replaced all template placeholders)
- Templates: .specify/templates/plan-template.md ✅ | .specify/templates/tasks-template.md ✅ |
  .specify/templates/spec-template.md ✅
- Follow-up TODOs: None
-->

# Super-Org Constitution

## Core Principles

### I. Code Quality

- **MUST**: Changes are scoped to the stated requirement; unrelated refactors and
  drive-by edits are prohibited unless explicitly part of the same change request.
- **MUST**: Code matches existing project conventions (naming, types, module layout,
  import style, error handling) unless a migration is explicitly approved.
- **MUST**: Public contracts (APIs, schemas, CLI flags, event payloads) are explicit,
  documented at the boundary, and versioned or backward-compatible per the plan.
- **MUST NOT**: Swallow errors with silent fallbacks or hard-coded substitute
  behavior; failures MUST surface for detection and correction.
- **SHOULD**: Prefer small, reviewable units of work; justify complexity in the plan
  when it materially exceeds the feature need.

*Rationale*: Predictable structure and honest failure modes keep the Paperclip +
Hermes integration trustworthy and maintainable.

### II. Testing Standards

- **MUST**: New or changed behavior that can be verified automatically MUST ship with
  automated tests at the appropriate level (unit, contract, integration) as defined in
  the implementation plan.
- **MUST**: Regressions for fixed defects MUST include a test that would have failed
  before the fix.
- **MUST**: Critical paths (auth, policy, idempotency, task lifecycle, memory
  promotion, external adapters) MUST have integration or contract coverage when
  touched, not only unit tests.
- **SHOULD**: Test names and structure reflect user-visible behavior or contract
  obligations, not implementation trivia.
- **MAY**: Defer or narrow automated coverage only when the feature spec records the
  exception, rationale, and follow-up; the plan’s Constitution Check MUST note it.

*Rationale*: The platform orchestrates agents and org policy; weak tests here amplify
operational and compliance risk.

### III. User Experience Consistency

- **MUST**: User-facing surfaces (CLI output, HTTP error shapes, admin UI, agent
  prompts surfaced to humans) use consistent terminology, status vocabulary, and
  formatting conventions documented or exemplified in the feature spec or design
  artifacts.
- **MUST**: Loading, empty, error, and success states are defined for each new flow;
  ambiguous or misleading copy is not acceptable for release.
- **MUST**: Accessibility and interaction expectations for shipped UI (keyboard,
  focus, contrast where applicable) meet the bar stated in the spec; if the spec is
  silent, follow existing product patterns in-repo.
- **SHOULD**: Reuse established components, tokens, and patterns before introducing
  new visual or interaction paradigms.

*Rationale*: Operators and end users interact with multiple services; inconsistency
increases mistakes and support load.

### IV. Performance & Efficiency

- **MUST**: Each feature’s plan MUST state measurable performance targets or budgets
  (e.g., latency percentiles, throughput, payload limits, UI frame/time thresholds)
  appropriate to the domain; where numbers are unknown, the plan MUST say so and
  capture how they will be validated.
- **MUST**: Hot paths (request handling, broker paths, serialization, retrieval)
  MUST avoid known anti-patterns called out in the plan (e.g., unbounded fan-out,
  N+1 I/O) unless justified in Complexity Tracking.
- **MUST**: Resource use (memory, connections, concurrent tasks) MUST remain bounded
  under documented load assumptions; unbounded queues or caches require explicit
  back-pressure or limits in design.
- **SHOULD**: Instrument or log sufficient timing and counts to validate budgets in
  staging or production-like environments before declaring done.

*Rationale*: The execution bridge, brokers, and agents scale together; implicit slowness
becomes systemic drag.

## Quality Gates & Review Expectations

- Reviews MUST confirm alignment with Core Principles I–IV, not only functional
  correctness.
- A change is not complete until tests mandated by Principle II exist and pass in CI
  (or the documented exception is approved).
- UX copy, states, and API error contracts MUST be checked against Principle III for
  any user-visible delta.
- Performance claims in the plan MUST be either verified or explicitly marked
  unverified with a follow-up task.

## Specification & Artifact Alignment

- Feature specs (`spec.md`) SHOULD express measurable success criteria and
  acceptance scenarios that support testing (Principle II) and UX consistency
  (Principle III).
- Implementation plans (`plan.md`) MUST complete the Constitution Check before
  research and design proceed; violations require Complexity Tracking entries.
- Task lists (`tasks.md`) MUST include testing and validation work commensurate with
  the change; omitting tests requires the same documented exception as Principle II.

## Governance

- This constitution supersedes informal habits when they conflict; features MUST
  comply or document justified exceptions in the plan.
- **Versioning**: Semantic versioning for this document. MAJOR: removal or incompatible
  redefinition of a principle. MINOR: new principle or materially expanded rule.
  PATCH: clarification or non-semantic wording.
- **Amendments**: Proposed changes are made via pull request or equivalent review;
  update `LAST_AMENDED`, bump version, refresh the Sync Impact Report comment, and align
  dependent templates in the same change when gates or mandatory wording change.
- **Compliance**: Spec authors, planners, implementers, and reviewers share
  responsibility; `/speckit.analyze` treats MUST violations as CRITICAL.

**Version**: 1.0.0 | **Ratified**: 2025-03-27 | **Last Amended**: 2025-03-27
