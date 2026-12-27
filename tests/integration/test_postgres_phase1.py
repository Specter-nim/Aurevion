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


def _headers(tenant_id: UUID, actor_id: str = "integration_tester") -> dict[str, str]:
    return {
        "X-Tenant-Id": str(tenant_id),
        "X-Actor-Id": actor_id,
        "X-Actor-Role": "data_steward",
    }


def test_phase1_postgres_crud_isolation_and_append_only_audit() -> None:
    import asyncpg

    settings = Settings.from_env()
    db = DatabaseManager(settings=settings)
    app = create_app(settings=settings, database=db)

    slug_a = f"it_tenant_a_{uuid4().hex[:8]}"
    slug_b = f"it_tenant_b_{uuid4().hex[:8]}"
    tenant_a: UUID | None = None
    tenant_b: UUID | None = None

    async def create_test_tenants() -> tuple[UUID, UUID]:
        conn = await asyncpg.connect(settings.asyncpg_dsn)
        try:
            id_a = await conn.fetchval(
                "INSERT INTO core.tenants (slug, name) VALUES ($1, $2) RETURNING id",
                slug_a,
                "Integration Tenant A",
            )
            id_b = await conn.fetchval(
                "INSERT INTO core.tenants (slug, name) VALUES ($1, $2) RETURNING id",
                slug_b,
                "Integration Tenant B",
            )
            return id_a, id_b
        finally:
            await conn.close()

    async def verify_audit_append_only(audit_id: UUID) -> None:
        conn = await asyncpg.connect(settings.asyncpg_dsn)
        try:
            with pytest.raises(asyncpg.RaiseError):
                await conn.execute(
                    "UPDATE audit.audit_logs SET action = 'tampered' WHERE id = $1",
                    audit_id,
                )
            with pytest.raises(asyncpg.RaiseError):
                await conn.execute(
                    "DELETE FROM audit.audit_logs WHERE id = $1",
                    audit_id,
                )
        finally:
            await conn.close()

    async def cleanup_non_audit_data(ids: list[UUID]) -> None:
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

    tenant_a, tenant_b = asyncio.run(create_test_tenants())
    try:
        with TestClient(app) as client:
            assert client.get("/health/db").status_code == 200

            e1_resp = client.post(
                "/api/v1/entities",
                headers=_headers(tenant_a),
                json={
                    "entity_type": "supplier",
                    "canonical_name": "Proveedor Alpha SA",
                    "risk_level": 3,
                    "attributes": {"risk": "high", "country": "ES"},
                },
            )
            assert e1_resp.status_code == 201
            e1_id = e1_resp.json()["id"]

            e2_resp = client.post(
                "/api/v1/entities",
                headers=_headers(tenant_a),
                json={
                    "entity_type": "beneficial_owner",
                    "canonical_name": "Carlos Mendez",
                    "risk_level": 2,
                },
            )
            assert e2_resp.status_code == 201
            e2_id = e2_resp.json()["id"]

            assert client.get(f"/api/v1/entities/{e1_id}", headers=_headers(tenant_b)).status_code == 404

            rel_resp = client.post(
                "/api/v1/relationships",
                headers=_headers(tenant_a),
                json={
                    "source_entity_id": e2_id,
                    "target_entity_id": e1_id,
                    "relation_type": "OWNS",
                    "risk_level": 3,
                },
            )
            assert rel_resp.status_code == 201

            case_resp = client.post(
                "/api/v1/cases",
                headers=_headers(tenant_a),
                json={
                    "case_code": f"KYC-{uuid4().hex[:6]}",
                    "title": "Revision Integracion Alpha",
                },
            )
            assert case_resp.status_code == 201
            case_id = case_resp.json()["id"]

            link_resp = client.post(
                f"/api/v1/cases/{case_id}/entities",
                headers=_headers(tenant_a),
                json={"entity_id": e1_id, "role_in_case": "subject"},
            )
            assert link_resp.status_code == 201

            doc_resp = client.post(
                "/api/v1/documents",
                headers=_headers(tenant_a),
                json={
                    "title": "Reporte Debida Diligencia",
                    "language": "spanish",
                    "content": f"Evidencia de riesgo alto para proveedor {uuid4().hex}",
                },
            )
            assert doc_resp.status_code == 201

            audit_resp = client.get(
                "/api/v1/audit-logs",
                headers=_headers(tenant_a),
                params={"entity_id": e1_id},
            )
            assert audit_resp.status_code == 200
            audit_items = audit_resp.json()["items"]
            assert len(audit_items) >= 1
            first_audit_id = UUID(audit_items[0]["id"])

        asyncio.run(verify_audit_append_only(first_audit_id))
    finally:
        asyncio.run(cleanup_non_audit_data([tenant_a, tenant_b]))
