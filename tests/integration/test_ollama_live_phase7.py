import asyncio
import os
from uuid import UUID, uuid4

from fastapi.testclient import TestClient
import pytest

from app.core.config import Settings
from app.core.database import DatabaseManager
from app.main import create_app
from tests.integration._cleanup import cleanup_test_tenants


pytestmark = [
    pytest.mark.integration,
    pytest.mark.skipif(
        os.getenv("AUREVION_RUN_INTEGRATION_TESTS") != "1"
        or os.getenv("AUREVION_RUN_OLLAMA_TESTS") != "1",
        reason="Set AUREVION_RUN_INTEGRATION_TESTS=1 and AUREVION_RUN_OLLAMA_TESTS=1 to run live Ollama tests",
    ),
]


def _headers(tenant_id: UUID) -> dict[str, str]:
    return {
        "X-Tenant-Id": str(tenant_id),
        "X-Actor-Id": "ollama_live_tester",
        "X-Actor-Role": "analyst",
    }


def test_phase7_live_ollama_embeddings_hybrid_search_and_kyc_agent() -> None:
    import asyncpg

    base_settings = Settings.from_env()
    settings = base_settings.model_copy(
        update={
            "embedding_provider": "ollama",
            "llm_provider": "ollama",
            "ollama_embed_model": os.getenv("AUREVION_OLLAMA_EMBED_MODEL", "nomic-embed-text"),
            "ollama_model": os.getenv("AUREVION_OLLAMA_MODEL", "llama3.1:8b"),
            "ollama_timeout_seconds": float(os.getenv("AUREVION_OLLAMA_TIMEOUT_SECONDS", "120.0")),
            "ollama_keep_alive": os.getenv("AUREVION_OLLAMA_KEEP_ALIVE", "10m"),
        }
    )
    db = DatabaseManager(settings=settings)
    app = create_app(settings=settings, database=db)

    slug = f"p7_ollama_{uuid4().hex[:8]}"

    async def create_tenant() -> UUID:
        conn = await asyncpg.connect(settings.asyncpg_dsn)
        try:
            return await conn.fetchval(
                "INSERT INTO core.tenants (slug, name) VALUES ($1, $2) RETURNING id",
                slug,
                "Phase7 Ollama Live Tenant",
            )
        finally:
            await conn.close()

    tenant_id = asyncio.run(create_tenant())
    try:
        with TestClient(app) as client:
            hdrs = _headers(tenant_id)
            e1 = client.post(
                "/api/v1/entities",
                headers=hdrs,
                json={"entity_type": "supplier", "canonical_name": "Andes Maritime Holdings", "risk_level": 1},
            ).json()["id"]
            e2 = client.post(
                "/api/v1/entities",
                headers=hdrs,
                json={"entity_type": "beneficial_owner", "canonical_name": "Director Offshore", "risk_level": 3},
            ).json()["id"]

            assert client.post(
                "/api/v1/relationships",
                headers=hdrs,
                json={"source_entity_id": e1, "target_entity_id": e2, "relation_type": "CONTROLS", "risk_level": 3},
            ).status_code == 201
            assert client.post(
                "/api/v1/relationships",
                headers=hdrs,
                json={"source_entity_id": e2, "target_entity_id": e1, "relation_type": "OWNS", "risk_level": 3},
            ).status_code == 201

            doc = client.post(
                "/api/v1/documents",
                headers=hdrs,
                json={
                    "title": "KYC Sanctions Screening Andes Maritime",
                    "language": "english",
                    "content": f"Circular beneficial ownership and sanctions compliance alert for Andes Maritime Holdings {uuid4().hex[:6]}",
                },
            )
            assert doc.status_code == 201
            doc_id = doc.json()["id"]

            emb = client.post(
                f"/api/v1/documents/{doc_id}/embeddings",
                headers=hdrs,
                json={"chunk_index": 0},
            )
            assert emb.status_code == 201
            assert emb.json()["dimensions"] == 768
            assert emb.json()["model_name"] == settings.ollama_embed_model

            hyb = client.post(
                "/api/v1/search/hybrid",
                headers=hdrs,
                json={"query": "sanctions circular ownership Andes Maritime", "lang": "english", "ef_search": 80},
            )
            assert hyb.status_code == 200
            assert hyb.json()["items"][0]["document_id"] == doc_id

            inv = client.post(
                "/api/v1/agents/kyc/investigate",
                headers=hdrs,
                json={
                    "entity_id": e1,
                    "query": "sanctions Andes Maritime",
                    "max_depth": 3,
                    "draft_type": "risk_summary",
                },
            )
            assert inv.status_code == 201
            body = inv.json()
            assert body["provider"] == "ollama"
            assert body["model_name"] == settings.ollama_model
            assert body["draft"]["status"] == "pending_approval"
            assert body["draft"]["payload"]["is_local"] is True
            assert len(body["draft"]["evidence_ids"]) >= 1

            audit = client.get(
                "/api/v1/audit-logs",
                headers=hdrs,
                params={"resource_id": body["draft"]["id"]},
            )
            assert audit.status_code == 200
            assert any(item["action"] == "agent.kyc_investigate" for item in audit.json()["items"])
    finally:
        asyncio.run(cleanup_test_tenants(settings.asyncpg_dsn, [tenant_id]))
