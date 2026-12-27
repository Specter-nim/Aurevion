BEGIN;

CREATE EXTENSION IF NOT EXISTS pgcrypto;
CREATE EXTENSION IF NOT EXISTS vector;

CREATE SCHEMA IF NOT EXISTS core;
CREATE SCHEMA IF NOT EXISTS docs;
CREATE SCHEMA IF NOT EXISTS ai;
CREATE SCHEMA IF NOT EXISTS audit;

CREATE TABLE IF NOT EXISTS core.tenants (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    slug VARCHAR(64) NOT NULL UNIQUE,
    name VARCHAR(200) NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'suspended', 'archived')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS core.entities (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES core.tenants(id) ON DELETE RESTRICT,
    entity_type VARCHAR(64) NOT NULL,
    canonical_name TEXT NOT NULL,
    risk_level SMALLINT NOT NULL DEFAULT 0 CHECK (risk_level BETWEEN 0 AND 3),
    status VARCHAR(20) NOT NULL DEFAULT 'active' CHECK (status IN ('active', 'archived', 'merged')),
    classification_level SMALLINT NOT NULL DEFAULT 2 CHECK (classification_level BETWEEN 0 AND 3),
    acl_tags TEXT[] NOT NULL DEFAULT ARRAY[]::TEXT[],
    attributes JSONB NOT NULL DEFAULT '{}'::JSONB,
    version INTEGER NOT NULL DEFAULT 1 CHECK (version >= 1),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    deleted_at TIMESTAMPTZ NULL
);

CREATE INDEX IF NOT EXISTS idx_entities_tenant_type_risk
    ON core.entities (tenant_id, entity_type, risk_level)
    WHERE deleted_at IS NULL;

CREATE INDEX IF NOT EXISTS idx_entities_attributes_gin
    ON core.entities USING GIN (attributes jsonb_path_ops);

CREATE TABLE IF NOT EXISTS docs.documents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES core.tenants(id) ON DELETE RESTRICT,
    title TEXT NOT NULL,
    source_uri TEXT NULL,
    sha256_hash CHAR(64) NOT NULL,
    language VARCHAR(16) NOT NULL DEFAULT 'spanish' CHECK (language IN ('spanish', 'english')),
    content TEXT NOT NULL,
    metadata JSONB NOT NULL DEFAULT '{}'::JSONB,
    fts_es TSVECTOR GENERATED ALWAYS AS (
        setweight(to_tsvector('spanish', COALESCE(title, '')), 'A') ||
        setweight(to_tsvector('spanish', COALESCE(content, '')), 'C')
    ) STORED,
    fts_en TSVECTOR GENERATED ALWAYS AS (
        setweight(to_tsvector('english', COALESCE(title, '')), 'A') ||
        setweight(to_tsvector('english', COALESCE(content, '')), 'C')
    ) STORED,
    classification_level SMALLINT NOT NULL DEFAULT 2 CHECK (classification_level BETWEEN 0 AND 3),
    acl_tags TEXT[] NOT NULL DEFAULT ARRAY[]::TEXT[],
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    deleted_at TIMESTAMPTZ NULL,
    CONSTRAINT uq_documents_tenant_sha256 UNIQUE (tenant_id, sha256_hash)
);

CREATE INDEX IF NOT EXISTS idx_documents_fts_es_gin
    ON docs.documents USING GIN (fts_es);

CREATE INDEX IF NOT EXISTS idx_documents_fts_en_gin
    ON docs.documents USING GIN (fts_en);

CREATE INDEX IF NOT EXISTS idx_documents_metadata_gin
    ON docs.documents USING GIN (metadata jsonb_path_ops);

CREATE TABLE IF NOT EXISTS docs.document_embeddings (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES core.tenants(id) ON DELETE RESTRICT,
    document_id UUID NOT NULL REFERENCES docs.documents(id) ON DELETE CASCADE,
    chunk_index INTEGER NOT NULL CHECK (chunk_index >= 0),
    chunk_text TEXT NOT NULL,
    source_locator JSONB NOT NULL DEFAULT '{}'::JSONB,
    model_name VARCHAR(128) NOT NULL,
    model_version VARCHAR(64) NOT NULL DEFAULT 'v1',
    embedding VECTOR(768) NOT NULL,
    classification_level SMALLINT NOT NULL DEFAULT 2 CHECK (classification_level BETWEEN 0 AND 3),
    acl_tags TEXT[] NOT NULL DEFAULT ARRAY[]::TEXT[],
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_doc_emb_versioned UNIQUE (document_id, chunk_index, model_name, model_version)
);

CREATE INDEX IF NOT EXISTS idx_doc_embeddings_tenant_model
    ON docs.document_embeddings (tenant_id, model_name, model_version);

CREATE INDEX IF NOT EXISTS idx_doc_embeddings_hnsw_cosine
    ON docs.document_embeddings USING hnsw (embedding vector_cosine_ops)
    WITH (m = 16, ef_construction = 64);

CREATE TABLE IF NOT EXISTS core.entity_relationships (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES core.tenants(id) ON DELETE RESTRICT,
    source_entity_id UUID NOT NULL REFERENCES core.entities(id) ON DELETE RESTRICT,
    target_entity_id UUID NOT NULL REFERENCES core.entities(id) ON DELETE RESTRICT,
    relation_type VARCHAR(64) NOT NULL,
    weight NUMERIC(4, 3) NOT NULL DEFAULT 1.000 CHECK (weight >= 0.000 AND weight <= 1.000),
    confidence NUMERIC(4, 3) NOT NULL DEFAULT 1.000 CHECK (confidence >= 0.000 AND confidence <= 1.000),
    risk_level SMALLINT NOT NULL DEFAULT 0 CHECK (risk_level BETWEEN 0 AND 3),
    valid_from TIMESTAMPTZ NULL,
    valid_to TIMESTAMPTZ NULL,
    evidence_document_id UUID NULL REFERENCES docs.documents(id) ON DELETE SET NULL,
    attributes JSONB NOT NULL DEFAULT '{}'::JSONB,
    classification_level SMALLINT NOT NULL DEFAULT 2 CHECK (classification_level BETWEEN 0 AND 3),
    acl_tags TEXT[] NOT NULL DEFAULT ARRAY[]::TEXT[],
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    deleted_at TIMESTAMPTZ NULL,
    CONSTRAINT chk_rel_no_self_loop CHECK (source_entity_id <> target_entity_id),
    CONSTRAINT chk_rel_valid_window CHECK (valid_to IS NULL OR valid_from IS NULL OR valid_to >= valid_from)
);

CREATE INDEX IF NOT EXISTS idx_rel_cycle_forward
    ON core.entity_relationships (tenant_id, source_entity_id, relation_type, risk_level)
    INCLUDE (target_entity_id, classification_level, weight)
    WHERE deleted_at IS NULL;

CREATE INDEX IF NOT EXISTS idx_rel_cycle_reverse
    ON core.entity_relationships (tenant_id, target_entity_id, relation_type)
    INCLUDE (source_entity_id, classification_level)
    WHERE deleted_at IS NULL;

CREATE TABLE IF NOT EXISTS core.cases (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES core.tenants(id) ON DELETE RESTRICT,
    case_code VARCHAR(64) NOT NULL,
    title VARCHAR(255) NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    status VARCHAR(20) NOT NULL DEFAULT 'open' CHECK (status IN ('open', 'in_review', 'closed', 'archived')),
    priority SMALLINT NOT NULL DEFAULT 1 CHECK (priority BETWEEN 0 AND 3),
    classification_level SMALLINT NOT NULL DEFAULT 2 CHECK (classification_level BETWEEN 0 AND 3),
    acl_tags TEXT[] NOT NULL DEFAULT ARRAY[]::TEXT[],
    created_by VARCHAR(128) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    deleted_at TIMESTAMPTZ NULL,
    CONSTRAINT uq_cases_tenant_code UNIQUE (tenant_id, case_code)
);

CREATE TABLE IF NOT EXISTS core.case_entities (
    tenant_id UUID NOT NULL REFERENCES core.tenants(id) ON DELETE RESTRICT,
    case_id UUID NOT NULL REFERENCES core.cases(id) ON DELETE CASCADE,
    entity_id UUID NOT NULL REFERENCES core.entities(id) ON DELETE RESTRICT,
    role_in_case VARCHAR(64) NOT NULL DEFAULT 'subject',
    added_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (case_id, entity_id)
);

CREATE TABLE IF NOT EXISTS ai.agent_drafts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES core.tenants(id) ON DELETE RESTRICT,
    case_id UUID NULL REFERENCES core.cases(id) ON DELETE SET NULL,
    draft_type VARCHAR(32) NOT NULL CHECK (draft_type IN ('entity', 'relationship', 'case_note', 'risk_summary')),
    payload JSONB NOT NULL,
    evidence_ids UUID[] NOT NULL CHECK (cardinality(evidence_ids) >= 1),
    status VARCHAR(24) NOT NULL DEFAULT 'pending_approval' CHECK (status IN ('pending_approval', 'approved', 'rejected')),
    requested_by VARCHAR(128) NOT NULL,
    reviewed_by VARCHAR(128) NULL,
    reviewed_at TIMESTAMPTZ NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_agent_drafts_tenant_status
    ON ai.agent_drafts (tenant_id, status, created_at DESC);

CREATE TABLE IF NOT EXISTS audit.audit_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES core.tenants(id) ON DELETE RESTRICT,
    actor_type VARCHAR(24) NOT NULL CHECK (actor_type IN ('human', 'ai_agent', 'service')),
    actor_id VARCHAR(128) NOT NULL,
    delegated_by_user_id VARCHAR(128) NULL,
    action VARCHAR(128) NOT NULL,
    resource_type VARCHAR(64) NOT NULL,
    resource_id VARCHAR(128) NULL,
    decision VARCHAR(16) NOT NULL CHECK (decision IN ('allow', 'deny')),
    correlation_id VARCHAR(128) NULL,
    context_json JSONB NOT NULL DEFAULT '{}'::JSONB,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_audit_logs_tenant_time
    ON audit.audit_logs (tenant_id, created_at DESC);

CREATE OR REPLACE FUNCTION audit.prevent_audit_mutation()
RETURNS TRIGGER
LANGUAGE plpgsql
AS $$
BEGIN
    RAISE EXCEPTION 'audit.audit_logs is append-only and cannot be modified or deleted';
END;
$$;

DROP TRIGGER IF EXISTS trg_audit_logs_no_update ON audit.audit_logs;
CREATE TRIGGER trg_audit_logs_no_update
    BEFORE UPDATE OR DELETE ON audit.audit_logs
    FOR EACH ROW EXECUTE FUNCTION audit.prevent_audit_mutation();

INSERT INTO core.tenants (slug, name)
VALUES ('default', 'Default Tenant')
ON CONFLICT (slug) DO NOTHING;

COMMIT;
