-- Evaluation history owned by eval-engine service DB
-- (memory broker may reference target_ids from other services)

CREATE TABLE IF NOT EXISTS evaluation_records (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    company_id UUID NOT NULL,
    target_type TEXT NOT NULL,
    target_id UUID NOT NULL,
    criteria JSONB NOT NULL DEFAULT '{}',
    scores JSONB NOT NULL DEFAULT '{}',
    decision TEXT NOT NULL,
    reviewer TEXT NOT NULL,
    notes TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_eval_company_target ON evaluation_records (company_id, target_type, target_id);
CREATE INDEX IF NOT EXISTS idx_eval_company_time ON evaluation_records (company_id, created_at DESC);
