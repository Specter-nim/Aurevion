import base64
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
from typing import Any
from uuid import UUID, uuid4

from fastapi.testclient import TestClient
import jwt
from pydantic import ValidationError
import pytest

from app.core.auth import (
    InMemoryRateLimiter,
    create_access_token,
    decode_access_token,
    hash_password,
    verify_password,
)
from app.core.config import Settings
from app.core.errors import UnauthorizedError
from app.main import create_app
from tests.test_api_v1_unit import InMemoryAuditRepo, InMemoryDB


ROOT = Path(__file__).resolve().parents[1]
TEST_SECRET = "unit-test-super-secret-jwt-key-minimum-32-chars"


class InMemoryAuthRepo:
    def __init__(self) -> None:
        self.users: dict[UUID, dict[str, Any]] = {}
        self.tokens: dict[str, dict[str, Any]] = {}

    async def create_user(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        email: str,
        password_hash: str,
        role: str,
    ) -> dict[str, Any]:
        now = datetime.now(timezone.utc)
        row = {
            "id": uuid4(),
            "tenant_id": tenant_id,
            "email": email.lower(),
            "password_hash": password_hash,
            "role": role,
            "is_active": True,
            "created_at": now,
            "updated_at": now,
        }
        self.users[row["id"]] = row
        return row

    async def get_user_by_email(self, conn: Any, *, tenant_id: UUID, email: str) -> dict[str, Any] | None:
        for u in self.users.values():
            if u["tenant_id"] == tenant_id and u["email"] == email.lower():
                return u
        return None

    async def get_user_by_id(self, conn: Any, *, tenant_id: UUID, user_id: UUID) -> dict[str, Any] | None:
        u = self.users.get(user_id)
        if u is None or u["tenant_id"] != tenant_id:
            return None
        return u

    async def store_refresh_token(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        user_id: UUID,
        token_hash: str,
        expires_at: datetime,
    ) -> dict[str, Any]:
        row = {
            "id": uuid4(),
            "tenant_id": tenant_id,
            "user_id": user_id,
            "token_hash": token_hash,
            "expires_at": expires_at,
            "revoked_at": None,
            "created_at": datetime.now(timezone.utc),
        }
        self.tokens[token_hash] = row
        return row

    async def get_active_refresh_token(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        token_hash: str,
    ) -> dict[str, Any] | None:
        row = self.tokens.get(token_hash)
        if row is None or row["tenant_id"] != tenant_id:
            return None
        if row["revoked_at"] is not None or row["expires_at"] <= datetime.now(timezone.utc):
            return None
        return row

    async def revoke_refresh_token(self, conn: Any, *, tenant_id: UUID, token_hash: str) -> bool:
        row = self.tokens.get(token_hash)
        if row is None or row["tenant_id"] != tenant_id or row["revoked_at"] is not None:
            return False
        row["revoked_at"] = datetime.now(timezone.utc)
        return True


def test_jwt_validation_rejects_expired_bad_sig_alg_none_and_wrong_claims() -> None:
    tenant_id = uuid4()
    token = create_access_token(
        subject="user-1",
        tenant_id=tenant_id,
        role="admin",
        email="admin@aurevion.local",
        secret=TEST_SECRET,
        issuer="aurevion-api",
        audience="aurevion-clients",
        ttl_minutes=15,
    )
    claims = decode_access_token(
        token,
        secret=TEST_SECRET,
        issuer="aurevion-api",
        audience="aurevion-clients",
    )
    assert claims["sub"] == "user-1"
    assert claims["tenant_id"] == str(tenant_id)

    with pytest.raises(UnauthorizedError):
        decode_access_token(
            token,
            secret="wrong-secret-key-with-more-than-32-characters",
            issuer="aurevion-api",
            audience="aurevion-clients",
        )

    with pytest.raises(UnauthorizedError):
        decode_access_token(
            token,
            secret=TEST_SECRET,
            issuer="wrong-issuer",
            audience="aurevion-clients",
        )

    with pytest.raises(UnauthorizedError):
        decode_access_token(
            token,
            secret=TEST_SECRET,
            issuer="aurevion-api",
            audience="wrong-audience",
        )

    expired = jwt.encode(
        {
            "sub": "user-1",
            "tenant_id": str(tenant_id),
            "role": "admin",
            "iss": "aurevion-api",
            "aud": "aurevion-clients",
            "iat": int((datetime.now(timezone.utc) - timedelta(hours=2)).timestamp()),
            "exp": int((datetime.now(timezone.utc) - timedelta(hours=1)).timestamp()),
        },
        TEST_SECRET,
        algorithm="HS256",
    )
    with pytest.raises(UnauthorizedError):
        decode_access_token(
            expired,
            secret=TEST_SECRET,
            issuer="aurevion-api",
            audience="aurevion-clients",
        )

    hdr = base64.urlsafe_b64encode(json.dumps({"alg": "none", "typ": "JWT"}).encode()).decode().rstrip("=")
    pld = base64.urlsafe_b64encode(
        json.dumps(
            {
                "sub": "user-1",
                "tenant_id": str(tenant_id),
                "role": "admin",
                "iss": "aurevion-api",
                "aud": "aurevion-clients",
                "iat": int(datetime.now(timezone.utc).timestamp()),
                "exp": int((datetime.now(timezone.utc) + timedelta(minutes=10)).timestamp()),
            }
        ).encode()
    ).decode().rstrip("=")
    alg_none_token = f"{hdr}.{pld}."
    with pytest.raises(UnauthorizedError):
        decode_access_token(
            alg_none_token,
            secret=TEST_SECRET,
            issuer="aurevion-api",
            audience="aurevion-clients",
        )

    pw_hash = hash_password("StrongPass123!")
    assert verify_password("StrongPass123!", pw_hash) is True
    assert verify_password("WrongPass", pw_hash) is False


def test_production_blocks_dev_headers_and_short_secret() -> None:
    with pytest.raises(ValidationError):
        Settings(env="production", allow_dev_headers=True, jwt_secret=TEST_SECRET)
    with pytest.raises(ValidationError):
        Settings(
            env="production",
            allow_dev_headers=False,
            allow_local_dev_auth_fallback=False,
            jwt_secret="too-short",
        )
    with pytest.raises(ValidationError):
        Settings(
            env="production",
            allow_dev_headers=False,
            allow_local_dev_auth_fallback=False,
            jwt_secret="REPLACE_WITH_AT_LEAST_32_RANDOM_CHARACTERS_SECRET",
            database_url="postgresql://aurevion_app:RealStrongPass123!@postgres:5432/aurevion_prod",
        )
    with pytest.raises(ValidationError):
        Settings(
            env="production",
            allow_dev_headers=False,
            allow_local_dev_auth_fallback=False,
            jwt_secret=TEST_SECRET,
            database_url="postgresql://aurevion_app:CHANGE_ME_LOCAL_ONLY@postgres:5432/aurevion_prod",
        )


def test_login_rate_limit_json_depth_and_security_headers() -> None:
    tenant_id = uuid4()
    auth_repo = InMemoryAuthRepo()
    audit_repo = InMemoryAuditRepo()
    settings = Settings(
        env="development",
        jwt_secret=TEST_SECRET,
        allow_dev_headers=False,
        login_rate_limit_max=2,
        login_rate_limit_window_seconds=60,
        max_json_depth=4,
    )
    app = create_app(
        settings=settings,
        database=InMemoryDB(connected=True),
        auth_repo=auth_repo,
        audit_repo=audit_repo,
        rate_limiter=InMemoryRateLimiter(max_attempts=2, window_seconds=60),
    )
    client = TestClient(app)

    r1 = client.post(
        "/api/v1/auth/login",
        json={"tenant_id": str(tenant_id), "email": "x@aurevion.local", "password": "Password123!"},
    )
    assert r1.status_code == 401
    assert r1.headers["x-content-type-options"] == "nosniff"
    assert r1.headers["x-frame-options"] == "DENY"
    assert r1.headers["referrer-policy"] == "no-referrer"
    assert r1.headers["cache-control"] == "no-store"

    r2 = client.post(
        "/api/v1/auth/login",
        json={"tenant_id": str(tenant_id), "email": "x@aurevion.local", "password": "Password123!"},
    )
    assert r2.status_code == 401

    r3 = client.post(
        "/api/v1/auth/login",
        json={"tenant_id": str(tenant_id), "email": "x@aurevion.local", "password": "Password123!"},
    )
    assert r3.status_code == 429

    deep: dict[str, Any] = {"a": {"b": {"c": {"d": {"e": 1}}}}}
    r_depth = client.post("/api/v1/auth/login", json=deep)
    assert r_depth.status_code == 400


def test_migration_0002_enforces_rls_and_non_superuser_role() -> None:
    sql = (ROOT / "migrations" / "0002_auth_and_rls.sql").read_text(encoding="utf-8")
    assert "CREATE TABLE IF NOT EXISTS core.users" in sql
    assert "CREATE TABLE IF NOT EXISTS core.refresh_tokens" in sql
    assert "NOBYPASSRLS" in sql
    assert "GRANT SELECT, INSERT ON audit.audit_logs TO aurevion_app;" in sql

    rls_tables = [
        "core.entities",
        "core.entity_relationships",
        "core.cases",
        "core.case_entities",
        "docs.documents",
        "docs.document_embeddings",
        "ai.agent_drafts",
        "audit.audit_logs",
        "core.users",
        "core.refresh_tokens",
    ]
    for table in rls_tables:
        assert f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY;" in sql
        assert f"ALTER TABLE {table} FORCE ROW LEVEL SECURITY;" in sql
