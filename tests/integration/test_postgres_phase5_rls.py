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


pytestmark = [
    pytest.mark.integration,
    pytest.mark.skipif(
        os.getenv("AUREVION_RUN_INTEGRATION_TESTS") != "1",
        reason="Set AUREVION_RUN_INTEGRATION_TESTS=1 to run PostgreSQL integration tests",
    ),
]


def test_phase5_jwt_flow_and_postgres_rls_isolation() -> None:
    import asyncpg

    base_settings = Settings.from_env()
    jwt_secret = base_settings.jwt_secret
    if len(jwt_secret) < 32:
        jwt_secret = "integration-test-jwt-secret-key-minimum-32-chars"
    settings = base_settings.model_copy(update={"jwt_secret": jwt_secret})
    db = DatabaseManager(settings=settings)
    app = create_app(settings=settings, database=db)

    slug_a = f"p5_tenant_a_{uuid4().hex[:8]}"
    slug_b = f"p5_tenant_b_{uuid4().hex[:8]}"
    admin_email = f"admin_{uuid4().hex[:6]}@aurevion.local"
    admin_password = "StrongAdminPassword123!"

    async def seed_tenants_and_admin() -> tuple[UUID, UUID]:
        conn = await asyncpg.connect(settings.asyncpg_dsn)
        try:
            async with conn.transaction():
                id_a = await conn.fetchval(
                    "INSERT INTO core.tenants (slug, name) VALUES ($1, $2) RETURNING id",
                    slug_a,
                    "Phase5 Tenant A",
                )
                id_b = await conn.fetchval(
                    "INSERT INTO core.tenants (slug, name) VALUES ($1, $2) RETURNING id",
                    slug_b,
                    "Phase5 Tenant B",
                )
                await conn.execute("SELECT set_config('app.current_tenant_id', $1, true)", str(id_a))
                await conn.execute(
                    """
                    INSERT INTO core.users (tenant_id, email, password_hash, role)
                    VALUES ($1, $2, $3, 'admin')
                    """,
                    id_a,
                    admin_email,
                    hash_password(admin_password),
                )
                await conn.execute(
                    """
                    INSERT INTO core.entities (tenant_id, entity_type, canonical_name, risk_level)
                    VALUES ($1, 'supplier', 'RLS Supplier A', 2)
                    """,
                    id_a,
                )
                await conn.execute("SELECT set_config('app.current_tenant_id', $1, true)", str(id_b))
                await conn.execute(
                    """
                    INSERT INTO core.entities (tenant_id, entity_type, canonical_name, risk_level)
                    VALUES ($1, 'supplier', 'RLS Supplier B', 3)
                    """,
                    id_b,
                )
                return id_a, id_b
        finally:
            await conn.close()

    async def verify_rls_without_where(id_a: UUID, id_b: UUID) -> None:
        conn = await asyncpg.connect(settings.asyncpg_dsn)
        try:
            async with conn.transaction():
                await conn.execute("SET LOCAL ROLE aurevion_app")
                rows_unset = await conn.fetch("SELECT id, tenant_id FROM core.entities")
                assert len(rows_unset) == 0

            async with conn.transaction():
                await conn.execute("SET LOCAL ROLE aurevion_app")
                await conn.execute("SELECT set_config('app.current_tenant_id', $1, true)", str(id_a))
                rows_a = await conn.fetch("SELECT id, tenant_id, canonical_name FROM core.entities")
                assert len(rows_a) == 1
                assert rows_a[0]["tenant_id"] == id_a
                assert rows_a[0]["canonical_name"] == "RLS Supplier A"

            async with conn.transaction():
                await conn.execute("SET LOCAL ROLE aurevion_app")
                await conn.execute("SELECT set_config('app.current_tenant_id', $1, true)", str(id_b))
                rows_b = await conn.fetch("SELECT id, tenant_id, canonical_name FROM core.entities")
                assert len(rows_b) == 1
                assert rows_b[0]["tenant_id"] == id_b
                assert rows_b[0]["canonical_name"] == "RLS Supplier B"
        finally:
            await conn.close()

    tenant_a, tenant_b = asyncio.run(seed_tenants_and_admin())
    try:
        with TestClient(app) as client:
            login_resp = client.post(
                "/api/v1/auth/login",
                json={
                    "tenant_id": str(tenant_a),
                    "email": admin_email,
                    "password": admin_password,
                },
            )
            assert login_resp.status_code == 200
            tokens = login_resp.json()
            bearer = {"Authorization": f"Bearer {tokens['access_token']}"}

            me_resp = client.get("/api/v1/auth/me", headers=bearer)
            assert me_resp.status_code == 200
            assert me_resp.json()["auth_method"] == "jwt"
            assert me_resp.json()["tenant_id"] == str(tenant_a)

            refresh_resp = client.post(
                "/api/v1/auth/refresh",
                json={"tenant_id": str(tenant_a), "refresh_token": tokens["refresh_token"]},
            )
            assert refresh_resp.status_code == 200
            new_tokens = refresh_resp.json()

            reuse_old = client.post(
                "/api/v1/auth/refresh",
                json={"tenant_id": str(tenant_a), "refresh_token": tokens["refresh_token"]},
            )
            assert reuse_old.status_code == 401

            logout_resp = client.post(
                "/api/v1/auth/logout",
                headers={"Authorization": f"Bearer {new_tokens['access_token']}"},
                json={"refresh_token": new_tokens["refresh_token"]},
            )
            assert logout_resp.status_code == 200
            assert logout_resp.json()["revoked"] is True

        asyncio.run(verify_rls_without_where(tenant_a, tenant_b))
    finally:
        asyncio.run(cleanup_test_tenants(settings.asyncpg_dsn, [tenant_a, tenant_b]))
