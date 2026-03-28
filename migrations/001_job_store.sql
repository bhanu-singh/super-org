-- Execution bridge job store + idempotency (PostgreSQL)
-- See specs/001-platform-integration-spec/data-model.md

CREATE TABLE IF NOT EXISTS jobs (
    job_id UUID PRIMARY KEY,
    company_id UUID NOT NULL,
    agent_id UUID NOT NULL,
    run_id UUID NOT NULL,
    task_id UUID,
    state TEXT NOT NULL,
    idempotency_key TEXT NOT NULL,
    task_packet_json JSONB,
    result_json JSONB,
    workspace_path TEXT,
    started_at TIMESTAMPTZ,
    finished_at TIMESTAMPTZ,
    timeout_sec INTEGER,
    grace_sec INTEGER,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT uq_jobs_company_idempotency UNIQUE (company_id, idempotency_key)
);

CREATE INDEX IF NOT EXISTS idx_jobs_company_run ON jobs (company_id, run_id);
CREATE INDEX IF NOT EXISTS idx_jobs_company_state ON jobs (company_id, state);
