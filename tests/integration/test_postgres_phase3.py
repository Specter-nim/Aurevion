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


def _headers(tenant_id: UUID, actor_id: str, role: str) -> dict[str, str]:
    return {
        "X-Tenant-Id": str(tenant_id),
        "X-Actor-Id": actor_id,
        "X-Actor-Role": role,
    }


def test_phase3_postgres_agent_hitl_approval_rejection_and_isolation() -> None:
    import asyncpg

    settings = Settings.from_env()
    db = DatabaseManager(settings=settings)
    app = create_app(settings=settings, database=db)

    slug_a = f"p3_tenant_a_{uuid4().hex[:8]}"
    slug_b = f"p3_tenant_b_{uuid4().hex[:8]}"

    async def create_tenants() -> tuple[UUID, UUID]:
        conn = await asyncpg.connect(settings.asyncpg_dsn)
        try:
            id_a = await conn.fetchval(
                "INSERT INTO core.tenants (slug, name) VALUES ($1, $2) RETURNING id",
                slug_a,
                "Phase3 Tenant A",
            )
            id_b = await conn.fetchval(
                "INSERT INTO core.tenants (slug, name) VALUES ($1, $2) RETURNING id",
                slug_b,
                "Phase3 Tenant B",
            )
            return id_a, id_b
        finally:
            await conn.close()

    async def cleanup(ids: list[UUID]) -> None:
        conn = await asyncpg.connect(settings.asyncpg_dsn)
        try:
            await conn.execute("DELETE FROM ai.agent_drafts WHERE tenant_id = ANY($1::uuid[])", ids)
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
            analyst_h = _headers(tenant_a, "analyst_p3", "analyst")
            reviewer_h = _headers(tenant_a, "reviewer_p3", "reviewer")
            other_reviewer_h = _headers(tenant_b, "reviewer_other", "reviewer")

            e1 = client.post(
                "/api/v1/entities",
                headers=analyst_h,
                json={"entity_type": "supplier", "canonical_name": "Shell Logistics P3", "risk_level": 1},
            ).json()["id"]
            e2 = client.post(
                "/api/v1/entities",
                headers=analyst_h,
                json={"entity_type": "beneficial_owner", "canonical_name": "Director P3", "risk_level": 2},
            ).json()["id"]

            assert client.post(
                "/api/v1/relationships",
                headers=analyst_h,
                json={"source_entity_id": e1, "target_entity_id": e2, "relation_type": "CONTROLS", "risk_level": 3},
            ).status_code == 201
            assert client.post(
                "/api/v1/relationships",
                headers=analyst_h,
                json={"source_entity_id": e2, "target_entity_id": e1, "relation_type": "OWNS", "risk_level": 3},
            ).status_code == 201

            doc = client.post(
                "/api/v1/documents",
                headers=analyst_h,
                json={
                    "title": "Alerta KYC Shell Logistics P3",
                    "language": "spanish",
                    "content": f"Evidencia de estructura circular y riesgo alto en Shell Logistics P3 {uuid4().hex[:6]}",
                },
            )
            assert doc.status_code == 201
            doc_id = doc.json()["id"]
            assert client.post(
                f"/api/v1/documents/{doc_id}/embeddings",
                headers=analyst_h,
                json={"chunk_index": 0},
            ).status_code == 201

            inv = client.post(
                "/api/v1/agents/kyc/investigate",
                headers=analyst_h,
                json={
                    "entity_id": e1,
                    "query": "Shell Logistics P3 riesgo",
                    "max_depth": 3,
                    "draft_type": "risk_summary",
                },
            )
            assert inv.status_code == 201
            draft1 = inv.json()["draft"]
            draft1_id = draft1["id"]
            assert draft1["status"] == "pending_approval"
            assert doc_id in draft1["evidence_ids"]
            assert draft1["payload"]["recommended_risk_level"] == 3

            assert client.get(f"/api/v1/agent-drafts/{draft1_id}", headers=other_reviewer_h).status_code == 404
            assert client.post(
                f"/api/v1/agent-drafts/{draft1_id}/approve",
                headers=other_reviewer_h,
                json={"apply_changes": True},
            ).status_code == 404

            approved = client.post(
                f"/api/v1/agent-drafts/{draft1_id}/approve",
                headers=reviewer_h,
                json={"apply_changes": True, "review_note": "Approved in integration test"},
            )
            assert approved.status_code == 200
            assert approved.json()["status"] == "approved"

            updated_entity = client.get(f"/api/v1/entities/{e1}", headers=analyst_h).json()
            assert updated_entity["risk_level"] == 3

            inv2 = client.post(
                "/api/v1/agents/kyc/investigate",
                headers=analyst_h,
                json={"entity_id": e1, "query": "Shell Logistics P3", "max_depth": 2},
            )
            assert inv2.status_code == 201
            draft2_id = inv2.json()["draft"]["id"]

            rejected = client.post(
                f"/api/v1/agent-drafts/{draft2_id}/reject",
                headers=reviewer_h,
                json={"reason": "Duplicate risk assessment already applied"},
            )
            assert rejected.status_code == 200
            assert rejected.json()["status"] == "rejected"

            audit_resp = client.get(
                "/api/v1/audit-logs",
                headers=reviewer_h,
                params={"resource_id": draft1_id},
            )
            assert audit_resp.status_code == 200
            actions = {item["action"] for item in audit_resp.json()["items"]}
            assert {"agent.kyc_investigate", "agent_draft.approve"} <= actions
    finally:
        asyncio.run(cleanup([tenant_a, tenant_b]))
