import asyncio
import os
from uuid import UUID, uuid4

import pytest
from fastapi.testclient import TestClient

from app.core.config import Settings
from app.core.database import DatabaseManager
from app.main import create_app


pytestmark = [
    pytest.mark.integration,
    pytest.mark.skipif(
        os.getenv("AUREVION_RUN_INTEGRATION_TESTS") != "1",
        reason="Set AUREVION_RUN_INTEGRATION_TESTS=1 to run PostgreSQL integration tests",
    ),
]


def _headers(tenant_id: UUID, actor_id: str = "phase2_tester") -> dict[str, str]:
    return {
        "X-Tenant-Id": str(tenant_id),
        "X-Actor-Id": actor_id,
        "X-Actor-Role": "data_steward",
    }


def test_phase2_postgres_cyclic_graph_and_hybrid_search() -> None:
    import asyncpg

    settings = Settings.from_env()
    db = DatabaseManager(settings=settings)
    app = create_app(settings=settings, database=db)

    slug_a = f"p2_tenant_a_{uuid4().hex[:8]}"
    slug_b = f"p2_tenant_b_{uuid4().hex[:8]}"

    async def create_tenants() -> tuple[UUID, UUID]:
        conn = await asyncpg.connect(settings.asyncpg_dsn)
        try:
            id_a = await conn.fetchval(
                "INSERT INTO core.tenants (slug, name) VALUES ($1, $2) RETURNING id",
                slug_a,
                "Phase2 Tenant A",
            )
            id_b = await conn.fetchval(
                "INSERT INTO core.tenants (slug, name) VALUES ($1, $2) RETURNING id",
                slug_b,
                "Phase2 Tenant B",
            )
            return id_a, id_b
        finally:
            await conn.close()

    async def cleanup(ids: list[UUID]) -> None:
        conn = await asyncpg.connect(settings.asyncpg_dsn)
        try:
            await conn.execute("DELETE FROM core.case_entities WHERE tenant_id = ANY($1::uuid[])", ids)
            await conn.execute("DELETE FROM core.entity_relationships WHERE tenant_id = ANY($1::uuid[])", ids)
            await conn.execute("DELETE FROM core.cases WHERE tenant_id = ANY($1::uuid[])", ids)
            await conn.execute("DELETE FROM docs.document_embeddings WHERE tenant_id = ANY($1::uuid[])", ids)
            await conn.execute("DELETE FROM docs.documents WHERE tenant_id = ANY($1::uuid[])", ids)
            await conn.execute("DELETE FROM core.entities WHERE tenant_id = ANY($1::uuid[])", ids)
        finally:
            await conn.close()

    tenant_a, tenant_b = asyncio.run(create_tenants())
    try:
        with TestClient(app) as client:
            node_a = client.post(
                "/api/v1/entities",
                headers=_headers(tenant_a),
                json={"entity_type": "organization", "canonical_name": "Holding Cycle A", "risk_level": 3},
            ).json()["id"]
            node_b = client.post(
                "/api/v1/entities",
                headers=_headers(tenant_a),
                json={"entity_type": "supplier", "canonical_name": "Supplier Cycle B", "risk_level": 3},
            ).json()["id"]
            node_c = client.post(
                "/api/v1/entities",
                headers=_headers(tenant_a),
                json={"entity_type": "beneficial_owner", "canonical_name": "Owner Cycle C", "risk_level": 2},
            ).json()["id"]

            assert client.post(
                "/api/v1/relationships",
                headers=_headers(tenant_a),
                json={"source_entity_id": node_a, "target_entity_id": node_b, "relation_type": "OWNS", "risk_level": 3},
            ).status_code == 201
            assert client.post(
                "/api/v1/relationships",
                headers=_headers(tenant_a),
                json={"source_entity_id": node_b, "target_entity_id": node_c, "relation_type": "SUPPLIES", "risk_level": 3},
            ).status_code == 201
            assert client.post(
                "/api/v1/relationships",
                headers=_headers(tenant_a),
                json={"source_entity_id": node_c, "target_entity_id": node_a, "relation_type": "CONTROLS", "risk_level": 3},
            ).status_code == 201

            graph_resp = client.post(
                "/api/v1/graph/traverse",
                headers=_headers(tenant_a),
                json={"root_entity_id": node_a, "max_depth": 4, "direction": "outbound"},
            )
            assert graph_resp.status_code == 200
            gdata = graph_resp.json()
            assert len(gdata["nodes"]) == 3
            assert len(gdata["edges"]) == 3
            assert gdata["cycles_detected"] >= 1
            assert gdata["truncated"] is False

            assert client.post(
                "/api/v1/graph/traverse",
                headers=_headers(tenant_b),
                json={"root_entity_id": node_a, "max_depth": 3},
            ).status_code == 404

            doc_es = client.post(
                "/api/v1/documents",
                headers=_headers(tenant_a),
                json={
                    "title": "Informe Cumplimiento Proveedor Offshore",
                    "language": "spanish",
                    "content": f"Analisis de debida diligencia y sanciones financieras del proveedor {uuid4().hex[:6]}",
                },
            )
            assert doc_es.status_code == 201
            doc_es_id = doc_es.json()["id"]

            doc_en = client.post(
                "/api/v1/documents",
                headers=_headers(tenant_a),
                json={
                    "title": "Beneficial Ownership Sanctions Audit",
                    "language": "english",
                    "content": f"High risk compliance screening for beneficial ownership structure {uuid4().hex[:6]}",
                },
            )
            assert doc_en.status_code == 201
            doc_en_id = doc_en.json()["id"]

            emb_es = client.post(
                f"/api/v1/documents/{doc_es_id}/embeddings",
                headers=_headers(tenant_a),
                json={"chunk_index": 0},
            )
            assert emb_es.status_code == 201
            emb_en = client.post(
                f"/api/v1/documents/{doc_en_id}/embeddings",
                headers=_headers(tenant_a),
                json={"chunk_index": 0},
            )
            assert emb_en.status_code == 201

            fts_es = client.post(
                "/api/v1/search/fts",
                headers=_headers(tenant_a),
                json={"query": "sanciones financieras", "lang": "spanish"},
            )
            assert fts_es.status_code == 200
            assert any(item["document_id"] == doc_es_id for item in fts_es.json()["items"])

            fts_en = client.post(
                "/api/v1/search/fts",
                headers=_headers(tenant_a),
                json={"query": "beneficial ownership", "lang": "english"},
            )
            assert fts_en.status_code == 200
            assert any(item["document_id"] == doc_en_id for item in fts_en.json()["items"])

            sem_resp = client.post(
                "/api/v1/search/semantic",
                headers=_headers(tenant_a),
                json={"query": "beneficial ownership compliance screening", "ef_search": 80},
            )
            assert sem_resp.status_code == 200
            assert sem_resp.json()["items"][0]["document_id"] == doc_en_id

            hyb_resp = client.post(
                "/api/v1/search/hybrid",
                headers=_headers(tenant_a),
                json={"query": "sanciones financieras proveedor", "lang": "spanish", "ef_search": 80, "rrf_k": 60},
            )
            assert hyb_resp.status_code == 200
            assert hyb_resp.json()["items"][0]["document_id"] == doc_es_id
            assert set(hyb_resp.json()["items"][0]["matched_modes"]) == {"fts", "semantic"}

            hyb_tenant_b = client.post(
                "/api/v1/search/hybrid",
                headers=_headers(tenant_b),
                json={"query": "sanciones financieras proveedor", "lang": "spanish", "ef_search": 80},
            )
            assert hyb_tenant_b.status_code == 200
            assert hyb_tenant_b.json()["total"] == 0
    finally:
        asyncio.run(cleanup([tenant_a, tenant_b]))
