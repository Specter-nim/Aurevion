from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def test_initial_sql_migration_covers_approved_schema() -> None:
    sql = (ROOT / "migrations" / "0001_initial_schema.sql").read_text(encoding="utf-8")
    required_fragments = [
        "CREATE EXTENSION IF NOT EXISTS vector;",
        "CREATE TABLE IF NOT EXISTS core.tenants",
        "CREATE TABLE IF NOT EXISTS core.entities",
        "CREATE TABLE IF NOT EXISTS core.entity_relationships",
        "CREATE TABLE IF NOT EXISTS docs.documents",
        "CREATE TABLE IF NOT EXISTS docs.document_embeddings",
        "CREATE TABLE IF NOT EXISTS core.cases",
        "CREATE TABLE IF NOT EXISTS ai.agent_drafts",
        "CREATE TABLE IF NOT EXISTS audit.audit_logs",
        "VECTOR(768)",
        "USING hnsw (embedding vector_cosine_ops)",
        "USING GIN (fts_es)",
        "USING GIN (fts_en)",
        "USING GIN (attributes jsonb_path_ops)",
        "idx_rel_cycle_forward",
        "audit.prevent_audit_mutation()",
        "BEFORE UPDATE OR DELETE ON audit.audit_logs",
    ]
    for fragment in required_fragments:
        assert fragment in sql, f"Missing SQL fragment: {fragment}"

    assert sql.count("tenant_id UUID NOT NULL REFERENCES core.tenants(id)") >= 8
    assert sql.count("(") == sql.count(")")


def test_docker_compose_dev_enforces_isolation_and_resource_budgets() -> None:
    compose = (ROOT / "docker-compose.dev.yml").read_text(encoding="utf-8")
    required_fragments = [
        "pgvector/pgvector:1.0.0-pg17-trixie",
        "container_name: aurevion-dev-postgres",
        "cpus: 1.0",
        "mem_limit: 1536m",
        "memswap_limit: 1536m",
        "effective_cache_size=1GB",
        "127.0.0.1:${AUREVION_DB_PORT:-5433}:5432",
        "aurevion_dev_pgdata:",
        "aurevion_dev_net:",
    ]
    for fragment in required_fragments:
        assert fragment in compose, f"Missing compose fragment: {fragment}"
    assert "0.0.0.0" not in compose
