BEGIN;

CREATE TABLE IF NOT EXISTS core.users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES core.tenants(id) ON DELETE RESTRICT,
    email VARCHAR(255) NOT NULL,
    password_hash TEXT NOT NULL,
    role VARCHAR(32) NOT NULL CHECK (
        role IN (
            'admin',
            'system_admin',
            'reviewer',
            'analyst_lead',
            'data_steward',
            'analyst',
            'viewer',
            'auditor_viewer'
        )
    ),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_users_tenant_email UNIQUE (tenant_id, email)
);

CREATE INDEX IF NOT EXISTS idx_users_tenant_email
    ON core.users (tenant_id, email);

CREATE TABLE IF NOT EXISTS core.refresh_tokens (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id UUID NOT NULL REFERENCES core.tenants(id) ON DELETE RESTRICT,
    user_id UUID NOT NULL REFERENCES core.users(id) ON DELETE CASCADE,
    token_hash CHAR(64) NOT NULL UNIQUE,
    expires_at TIMESTAMPTZ NOT NULL,
    revoked_at TIMESTAMPTZ NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_refresh_tokens_tenant_user
    ON core.refresh_tokens (tenant_id, user_id);

DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'aurevion_app') THEN
        CREATE ROLE aurevion_app NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOBYPASSRLS;
    ELSE
        ALTER ROLE aurevion_app NOSUPERUSER NOCREATEDB NOCREATEROLE NOBYPASSRLS;
    END IF;
END
$$;

GRANT USAGE ON SCHEMA core, docs, ai, audit TO aurevion_app;

GRANT SELECT, INSERT, UPDATE, DELETE ON
    core.tenants,
    core.users,
    core.refresh_tokens,
    core.entities,
    core.entity_relationships,
    core.cases,
    core.case_entities,
    docs.documents,
    docs.document_embeddings,
    ai.agent_drafts
TO aurevion_app;

REVOKE ALL ON audit.audit_logs FROM aurevion_app;
GRANT SELECT, INSERT ON audit.audit_logs TO aurevion_app;

ALTER TABLE core.entities ENABLE ROW LEVEL SECURITY;
ALTER TABLE core.entities FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation_entities ON core.entities;
CREATE POLICY tenant_isolation_entities ON core.entities
    FOR ALL
    USING (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), '')::uuid)
    WITH CHECK (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), '')::uuid);

ALTER TABLE core.entity_relationships ENABLE ROW LEVEL SECURITY;
ALTER TABLE core.entity_relationships FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation_entity_relationships ON core.entity_relationships;
CREATE POLICY tenant_isolation_entity_relationships ON core.entity_relationships
    FOR ALL
    USING (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), '')::uuid)
    WITH CHECK (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), '')::uuid);

ALTER TABLE core.cases ENABLE ROW LEVEL SECURITY;
ALTER TABLE core.cases FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation_cases ON core.cases;
CREATE POLICY tenant_isolation_cases ON core.cases
    FOR ALL
    USING (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), '')::uuid)
    WITH CHECK (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), '')::uuid);

ALTER TABLE core.case_entities ENABLE ROW LEVEL SECURITY;
ALTER TABLE core.case_entities FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation_case_entities ON core.case_entities;
CREATE POLICY tenant_isolation_case_entities ON core.case_entities
    FOR ALL
    USING (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), '')::uuid)
    WITH CHECK (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), '')::uuid);

ALTER TABLE docs.documents ENABLE ROW LEVEL SECURITY;
ALTER TABLE docs.documents FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation_documents ON docs.documents;
CREATE POLICY tenant_isolation_documents ON docs.documents
    FOR ALL
    USING (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), '')::uuid)
    WITH CHECK (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), '')::uuid);

ALTER TABLE docs.document_embeddings ENABLE ROW LEVEL SECURITY;
ALTER TABLE docs.document_embeddings FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation_document_embeddings ON docs.document_embeddings;
CREATE POLICY tenant_isolation_document_embeddings ON docs.document_embeddings
    FOR ALL
    USING (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), '')::uuid)
    WITH CHECK (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), '')::uuid);

ALTER TABLE ai.agent_drafts ENABLE ROW LEVEL SECURITY;
ALTER TABLE ai.agent_drafts FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation_agent_drafts ON ai.agent_drafts;
CREATE POLICY tenant_isolation_agent_drafts ON ai.agent_drafts
    FOR ALL
    USING (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), '')::uuid)
    WITH CHECK (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), '')::uuid);

ALTER TABLE audit.audit_logs ENABLE ROW LEVEL SECURITY;
ALTER TABLE audit.audit_logs FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation_audit_logs ON audit.audit_logs;
CREATE POLICY tenant_isolation_audit_logs ON audit.audit_logs
    FOR ALL
    USING (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), '')::uuid)
    WITH CHECK (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), '')::uuid);

ALTER TABLE core.users ENABLE ROW LEVEL SECURITY;
ALTER TABLE core.users FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation_users ON core.users;
CREATE POLICY tenant_isolation_users ON core.users
    FOR ALL
    USING (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), '')::uuid)
    WITH CHECK (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), '')::uuid);

ALTER TABLE core.refresh_tokens ENABLE ROW LEVEL SECURITY;
ALTER TABLE core.refresh_tokens FORCE ROW LEVEL SECURITY;
DROP POLICY IF EXISTS tenant_isolation_refresh_tokens ON core.refresh_tokens;
CREATE POLICY tenant_isolation_refresh_tokens ON core.refresh_tokens
    FOR ALL
    USING (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), '')::uuid)
    WITH CHECK (tenant_id = NULLIF(current_setting('app.current_tenant_id', true), '')::uuid);

COMMIT;
