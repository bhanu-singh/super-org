-- Memory broker core tables (PostgreSQL + pgvector)
-- See specs/001-platform-integration-spec/data-model.md

CREATE EXTENSION IF NOT EXISTS vector;

CREATE TABLE IF NOT EXISTS memory_items (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    company_id UUID NOT NULL,
    source_agent UUID NOT NULL,
    source_task UUID,
    source_run UUID,
    content TEXT NOT NULL,
    summary TEXT,
    content_hash TEXT NOT NULL,
    scope TEXT NOT NULL CHECK (scope IN ('private', 'team', 'company')),
    memory_type TEXT NOT NULL,
    sensitivity TEXT NOT NULL DEFAULT 'internal',
    team_tag TEXT,
    tags TEXT[],
    embedding vector(1536),
    quality_score DOUBLE PRECISION,
    approval_state TEXT NOT NULL DEFAULT 'draft',
    superseded_by UUID REFERENCES memory_items (id),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_memory_scope ON memory_items (company_id, scope, approval_state);
CREATE INDEX IF NOT EXISTS idx_memory_fts ON memory_items USING gin (to_tsvector('english', content));

CREATE TABLE IF NOT EXISTS skill_assets (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    company_id UUID NOT NULL,
    name TEXT NOT NULL,
    category TEXT,
    owner_agent UUID NOT NULL,
    version TEXT NOT NULL DEFAULT '1.0.0',
    content TEXT NOT NULL,
    content_hash TEXT NOT NULL,
    description TEXT,
    tags TEXT[],
    publication_state TEXT NOT NULL DEFAULT 'draft',
    eval_pass_count INTEGER NOT NULL DEFAULT 0,
    eval_fail_count INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CONSTRAINT uq_skill_company_name_version UNIQUE (company_id, name, version)
);

-- Collector snapshot for MEMORY.md / skills diff (employee_id = logical worker UUID)
CREATE TABLE IF NOT EXISTS memory_snapshots (
    employee_id UUID NOT NULL PRIMARY KEY,
    memory_md_hash TEXT,
    user_md_hash TEXT,
    skills_manifest_hash TEXT,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
