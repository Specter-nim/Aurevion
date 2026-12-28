from datetime import datetime
from typing import Any
from uuid import UUID


class AuthRepository:
    async def create_user(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        email: str,
        password_hash: str,
        role: str,
    ) -> dict[str, Any]:
        row = await conn.fetchrow(
            """
            INSERT INTO core.users (tenant_id, email, password_hash, role)
            VALUES ($1, $2, $3, $4)
            RETURNING id, tenant_id, email, role, is_active, created_at, updated_at
            """,
            tenant_id,
            email.lower(),
            password_hash,
            role,
        )
        return dict(row)

    async def get_user_by_email(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        email: str,
    ) -> dict[str, Any] | None:
        row = await conn.fetchrow(
            """
            SELECT id, tenant_id, email, password_hash, role, is_active, created_at, updated_at
            FROM core.users
            WHERE tenant_id = $1 AND email = $2
            """,
            tenant_id,
            email.lower(),
        )
        return dict(row) if row is not None else None

    async def get_user_by_id(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        user_id: UUID,
    ) -> dict[str, Any] | None:
        row = await conn.fetchrow(
            """
            SELECT id, tenant_id, email, role, is_active, created_at, updated_at
            FROM core.users
            WHERE tenant_id = $1 AND id = $2
            """,
            tenant_id,
            user_id,
        )
        return dict(row) if row is not None else None

    async def store_refresh_token(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        user_id: UUID,
        token_hash: str,
        expires_at: datetime,
    ) -> dict[str, Any]:
        row = await conn.fetchrow(
            """
            INSERT INTO core.refresh_tokens (tenant_id, user_id, token_hash, expires_at)
            VALUES ($1, $2, $3, $4)
            RETURNING id, tenant_id, user_id, token_hash, expires_at, revoked_at, created_at
            """,
            tenant_id,
            user_id,
            token_hash,
            expires_at,
        )
        return dict(row)

    async def get_active_refresh_token(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        token_hash: str,
    ) -> dict[str, Any] | None:
        row = await conn.fetchrow(
            """
            SELECT id, tenant_id, user_id, token_hash, expires_at, revoked_at, created_at
            FROM core.refresh_tokens
            WHERE tenant_id = $1
              AND token_hash = $2
              AND revoked_at IS NULL
              AND expires_at > NOW()
            """,
            tenant_id,
            token_hash,
        )
        return dict(row) if row is not None else None

    async def revoke_refresh_token(
        self,
        conn: Any,
        *,
        tenant_id: UUID,
        token_hash: str,
    ) -> bool:
        result = await conn.execute(
            """
            UPDATE core.refresh_tokens
            SET revoked_at = NOW()
            WHERE tenant_id = $1 AND token_hash = $2 AND revoked_at IS NULL
            """,
            tenant_id,
            token_hash,
        )
        return result.endswith("1")
