-- Policy decisions and operator overrides (append-oriented audit)

CREATE TABLE IF NOT EXISTS policy_audit_events (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    company_id UUID NOT NULL,
    actor TEXT NOT NULL,
    event_type TEXT NOT NULL,
    agent_id UUID,
    payload JSONB NOT NULL DEFAULT '{}',
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_policy_audit_company_time ON policy_audit_events (company_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_policy_audit_agent ON policy_audit_events (company_id, agent_id);
