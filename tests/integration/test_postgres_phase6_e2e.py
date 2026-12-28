import asyncio
import os
from uuid import UUID, uuid4

from fastapi.testclient import TestClient
import pytest

from app.core.auth import hash_password
from app.core.config import Settings
from app.core.database import DatabaseManager
from app.main import create_app
from tests.integration._cleanup import cleanup_test_tenants


APP_DSN = os.getenv("AUREVION_VERIFY_APP_DSN", "")
ADMIN_DSN = os.getenv("AUREVION_VERIFY_ADMIN_DSN", "")

pytestmark = [
    pytest.mark.integration,
    pytest.mark.skipif(
        not APP_DSN or not ADMIN_DSN,
        reason="Set AUREVION_VERIFY_APP_DSN and AUREVION_VERIFY_ADMIN_DSN to run non-superuser E2E test",
    ),
]


def test_phase6_non_superuser_aurevion_app_full_e2e_and_rls() -> None:
    import asyncpg

    jwt_secret = os.getenv(
        "AUREVION_VERIFY_JWT_SECRET",
        "verify-phase6-e2e-jwt-secret-key-with-32-plus-chars",
    )
    settings = Settings(
        env="production",
        database_url=APP_DSN,
        auth_mode="jwt",
        allow_dev_headers=False,
        allow_local_dev_auth_fallback=False,
        jwt_secret=jwt_secret,
    )
    db = DatabaseManager(settings=settings)
    app = create_app(settings=settings, database=db)

    slug_a = f"p6_a_{uuid4().hex[:8]}"
    slug_b = f"p6_b_{uuid4().hex[:8]}"
    email_a = f"reviewer_a_{uuid4().hex[:6]}@aurevion.local"
    email_b = f"reviewer_b_{uuid4().hex[:6]}@aurevion.local"
    password = "Phase6StrongPassword123!"

    async def verify_role_and_seed() -> tuple[UUID, UUID]:
        conn = await asyncpg.connect(ADMIN_DSN)
        try:
            role_row = await conn.fetchrow(
                "SELECT rolsuper, rolbypassrls FROM pg_roles WHERE rolname = 'aurevion_app'"
            )
            assert role_row is not None
            assert role_row["rolsuper"] is False
            assert role_row["rolbypassrls"] is False

            async with conn.transaction():
                id_a = await conn.fetchval(
                    "INSERT INTO core.tenants (slug, name) VALUES ($1, $2) RETURNING id",
                    slug_a,
                    "Phase6 Tenant A",
                )
                id_b = await conn.fetchval(
                    "INSERT INTO core.tenants (slug, name) VALUES ($1, $2) RETURNING id",
                    slug_b,
                    "Phase6 Tenant B",
                )
                await conn.execute("SELECT set_config('app.current_tenant_id', $1, true)", str(id_a))
                await conn.execute(
                    "INSERT INTO core.users (tenant_id, email, password_hash, role) VALUES ($1, $2, $3, 'reviewer')",
                    id_a,
                    email_a,
                    hash_password(password),
                )
                await conn.execute("SELECT set_config('app.current_tenant_id', $1, true)", str(id_b))
                await conn.execute(
                    "INSERT INTO core.users (tenant_id, email, password_hash, role) VALUES ($1, $2, $3, 'reviewer')",
                    id_b,
                    email_b,
                    hash_password(password),
                )
                return id_a, id_b
        finally:
            await conn.close()

    async def verify_app_cannot_mutate_audit(tenant_id: UUID, audit_id: UUID) -> None:
        conn = await asyncpg.connect(APP_DSN)
        try:
            async with conn.transaction():
                await conn.execute("SELECT set_config('app.current_tenant_id', $1, true)", str(tenant_id))
                with pytest.raises((asyncpg.InsufficientPrivilegeError, asyncpg.RaiseError)):
                    await conn.execute(
                        "UPDATE audit.audit_logs SET action = 'tampered' WHERE id = $1",
                        audit_id,
                    )
            async with conn.transaction():
                await conn.execute("SELECT set_config('app.current_tenant_id', $1, true)", str(tenant_id))
                with pytest.raises((asyncpg.InsufficientPrivilegeError, asyncpg.RaiseError)):
                    await conn.execute(
                        "DELETE FROM audit.audit_logs WHERE id = $1",
                        audit_id,
                    )
        finally:
            await conn.close()

    tenant_a, tenant_b = asyncio.run(verify_role_and_seed())
    try:
        with TestClient(app) as client:
            login_a = client.post(
                "/api/v1/auth/login",
                json={"tenant_id": str(tenant_a), "email": email_a, "password": password},
            )
            assert login_a.status_code == 200
            tokens_a = login_a.json()
            hdr_a = {"Authorization": f"Bearer {tokens_a['access_token']}"}

            login_b = client.post(
                "/api/v1/auth/login",
                json={"tenant_id": str(tenant_b), "email": email_b, "password": password},
            )
            assert login_b.status_code == 200
            hdr_b = {"Authorization": f"Bearer {login_b.json()['access_token']}"}

            me_a = client.get("/api/v1/auth/me", headers=hdr_a)
            assert me_a.status_code == 200
            assert me_a.json()["auth_method"] == "jwt"

            e1 = client.post(
                "/api/v1/entities",
                headers=hdr_a,
                json={"entity_type": "supplier", "canonical_name": "E2E Maritime SA", "risk_level": 1},
            ).json()["id"]
            e2 = client.post(
                "/api/v1/entities",
                headers=hdr_a,
                json={"entity_type": "beneficial_owner", "canonical_name": "E2E Owner", "risk_level": 2},
            ).json()["id"]

            assert client.post(
                "/api/v1/relationships",
                headers=hdr_a,
                json={"source_entity_id": e1, "target_entity_id": e2, "relation_type": "CONTROLS", "risk_level": 3},
            ).status_code == 201
            assert client.post(
                "/api/v1/relationships",
                headers=hdr_a,
                json={"source_entity_id": e2, "target_entity_id": e1, "relation_type": "OWNS", "risk_level": 3},
            ).status_code == 201

            case_id = client.post(
                "/api/v1/cases",
                headers=hdr_a,
                json={"case_code": f"P6-{uuid4().hex[:6]}", "title": "E2E Non-Superuser Case"},
            ).json()["id"]
            assert client.post(
                f"/api/v1/cases/{case_id}/entities",
                headers=hdr_a,
                json={"entity_id": e1, "role_in_case": "subject"},
            ).status_code == 201

            doc_id = client.post(
                "/api/v1/documents",
                headers=hdr_a,
                json={
                    "title": "E2E Maritime Sanctions Report",
                    "language": "english",
                    "content": f"High risk sanctions circular ownership structure E2E Maritime SA {uuid4().hex[:6]}",
                },
            ).json()["id"]
            assert client.post(
                f"/api/v1/documents/{doc_id}/embeddings",
                headers=hdr_a,
                json={"chunk_index": 0},
            ).status_code == 201

            graph = client.post(
                "/api/v1/graph/traverse",
                headers=hdr_a,
                json={"root_entity_id": e1, "max_depth": 3, "direction": "outbound"},
            )
            assert graph.status_code == 200
            assert graph.json()["cycles_detected"] >= 1

            hyb = client.post(
                "/api/v1/search/hybrid",
                headers=hdr_a,
                json={"query": "sanctions circular ownership Maritime", "lang": "english", "ef_search": 80},
            )
            assert hyb.status_code == 200
            assert hyb.json()["items"][0]["document_id"] == doc_id

            inv = client.post(
                "/api/v1/agents/kyc/investigate",
                headers=hdr_a,
                json={"entity_id": e1, "case_id": case_id, "query": "sanctions Maritime", "max_depth": 3},
            )
            assert inv.status_code == 201
            draft_id = inv.json()["draft"]["id"]

            assert client.get(f"/api/v1/entities/{e1}", headers=hdr_b).status_code == 404
            assert client.get(f"/api/v1/agent-drafts/{draft_id}", headers=hdr_b).status_code == 404
            assert client.post(
                "/api/v1/search/hybrid",
                headers=hdr_b,
                json={"query": "sanctions circular ownership Maritime"},
            ).json()["total"] == 0
            assert client.get("/api/v1/audit-logs", headers=hdr_b, params={"resource_id": draft_id}).json()["total"] == 0

            approved = client.post(
                f"/api/v1/agent-drafts/{draft_id}/approve",
                headers=hdr_a,
                json={"apply_changes": True, "review_note": "E2E approved"},
            )
            assert approved.status_code == 200
            assert approved.json()["status"] == "approved"

            audit_items = client.get(
                "/api/v1/audit-logs",
                headers=hdr_a,
                params={"resource_id": draft_id},
            ).json()["items"]
            assert len(audit_items) >= 2
            audit_id = UUID(audit_items[0]["id"])

            refreshed = client.post(
                "/api/v1/auth/refresh",
                json={"tenant_id": str(tenant_a), "refresh_token": tokens_a["refresh_token"]},
            )
            assert refreshed.status_code == 200
            new_tokens = refreshed.json()

            logged_out = client.post(
                "/api/v1/auth/logout",
                headers={"Authorization": f"Bearer {new_tokens['access_token']}"},
                json={"refresh_token": new_tokens["refresh_token"]},
            )
            assert logged_out.status_code == 200
            assert logged_out.json()["revoked"] is True

            reuse = client.post(
                "/api/v1/auth/refresh",
                json={"tenant_id": str(tenant_a), "refresh_token": new_tokens["refresh_token"]},
            )
            assert reuse.status_code == 401

        asyncio.run(verify_app_cannot_mutate_audit(tenant_a, audit_id))
    finally:
        asyncio.run(cleanup_test_tenants(ADMIN_DSN, [tenant_a, tenant_b]))
