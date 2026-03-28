# API and event contracts

Artifacts for this feature plan. Implementations SHOULD validate requests and
responses against these documents in CI (schema tests, schemathesis, or equivalent).

| Artifact | Description |
|----------|-------------|
| [org-adaptor-execute.md](./org-adaptor-execute.md) | Paperclip → execution bridge HTTP contract (Compose service **`super-org`**, repo root build) |
| [task-packet.schema.json](./task-packet.schema.json) | Canonical internal work packet (JSON Schema) |
| [event-envelope.schema.json](./event-envelope.schema.json) | Event bus envelope |

Service-specific REST summaries for **memory-broker**, **policy-engine**, and
**eval-engine** are defined in `docs/system-architecture.md` §8–10; extract OpenAPI
in a follow-up task if machine-readable specs are required per service repo layout.
