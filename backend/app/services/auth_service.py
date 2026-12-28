from datetime import datetime, timedelta, timezone
from typing import Any

from app.core.auth import (
    InMemoryRateLimiter,
    create_access_token,
    generate_refresh_token,
    hash_password,
    hash_refresh_token,
    verify_password,
)
from app.core.config import Settings
from app.core.errors import ConflictError, UnauthorizedError
from app.core.security import RequestContext, require_admin_access
from app.repositories.audit_repository import AuditRepository
from app.repositories.auth_repository import AuthRepository
from app.schemas.auth import LoginRequest, LogoutRequest, RefreshRequest, UserCreateRequest


class AuthService:
    def __init__(
        self,
        db: Any,
        settings: Settings,
        auth_repo: AuthRepository | None = None,
        audit_repo: AuditRepository | None = None,
        rate_limiter: InMemoryRateLimiter | None = None,
    ) -> None:
        self._db = db
        self._settings = settings
        self._auth_repo = auth_repo or AuthRepository()
        self._audit_repo = audit_repo or AuditRepository()
        self._rate_limiter = rate_limiter or InMemoryRateLimiter(
            max_attempts=settings.login_rate_limit_max,
            window_seconds=settings.login_rate_limit_window_seconds,
        )

    async def login(
        self,
        payload: LoginRequest,
        *,
        client_ip: str,
        correlation_id: str,
    ) -> dict[str, Any]:
        rate_key = f"{client_ip}:{payload.tenant_id}:{payload.email.lower()}"
        self._rate_limiter.check_and_record(rate_key)

        async with self._db.transaction(tenant_id=payload.tenant_id) as conn:
            user = await self._auth_repo.get_user_by_email(
                conn,
                tenant_id=payload.tenant_id,
                email=payload.email,
            )
            valid = (
                user is not None
                and bool(user.get("is_active"))
                and verify_password(payload.password, str(user["password_hash"]))
            )
            if not valid or user is None:
                await self._audit_repo.insert_log(
                    conn,
                    tenant_id=payload.tenant_id,
                    actor_type="human",
                    actor_id=payload.email.lower(),
                    action="auth.login",
                    resource_type="user",
                    resource_id=str(user["id"]) if user is not None else None,
                    decision="deny",
                    correlation_id=correlation_id,
                    context_json={"client_ip": client_ip, "reason": "invalid_credentials"},
                )
                raise UnauthorizedError("Invalid credentials")

            access_token = create_access_token(
                subject=str(user["id"]),
                tenant_id=payload.tenant_id,
                role=str(user["role"]),
                email=str(user["email"]),
                secret=self._settings.jwt_secret,
                issuer=self._settings.jwt_issuer,
                audience=self._settings.jwt_audience,
                ttl_minutes=self._settings.jwt_access_ttl_minutes,
            )
            raw_refresh = generate_refresh_token()
            refresh_hash = hash_refresh_token(raw_refresh)
            expires_at = datetime.now(timezone.utc) + timedelta(
                days=self._settings.jwt_refresh_ttl_days
            )
            await self._auth_repo.store_refresh_token(
                conn,
                tenant_id=payload.tenant_id,
                user_id=user["id"],
                token_hash=refresh_hash,
                expires_at=expires_at,
            )
            await self._audit_repo.insert_log(
                conn,
                tenant_id=payload.tenant_id,
                actor_type="human",
                actor_id=str(user["id"]),
                action="auth.login",
                resource_type="user",
                resource_id=str(user["id"]),
                decision="allow",
                correlation_id=correlation_id,
                context_json={"client_ip": client_ip, "role": user["role"]},
            )
            return {
                "access_token": access_token,
                "refresh_token": raw_refresh,
                "token_type": "bearer",
                "expires_in": self._settings.jwt_access_ttl_minutes * 60,
                "user": {
                    "id": user["id"],
                    "tenant_id": user["tenant_id"],
                    "email": user["email"],
                    "role": user["role"],
                    "is_active": user["is_active"],
                    "created_at": user["created_at"],
                },
            }

    async def refresh(
        self,
        payload: RefreshRequest,
        *,
        correlation_id: str,
    ) -> dict[str, Any]:
        token_hash = hash_refresh_token(payload.refresh_token)
        async with self._db.transaction(tenant_id=payload.tenant_id) as conn:
            token_row = await self._auth_repo.get_active_refresh_token(
                conn,
                tenant_id=payload.tenant_id,
                token_hash=token_hash,
            )
            if token_row is None:
                raise UnauthorizedError("Invalid or expired refresh token")

            user = await self._auth_repo.get_user_by_id(
                conn,
                tenant_id=payload.tenant_id,
                user_id=token_row["user_id"],
            )
            if user is None or not user["is_active"]:
                raise UnauthorizedError("User account is inactive")

            await self._auth_repo.revoke_refresh_token(
                conn,
                tenant_id=payload.tenant_id,
                token_hash=token_hash,
            )
            new_raw_refresh = generate_refresh_token()
            new_refresh_hash = hash_refresh_token(new_raw_refresh)
            expires_at = datetime.now(timezone.utc) + timedelta(
                days=self._settings.jwt_refresh_ttl_days
            )
            await self._auth_repo.store_refresh_token(
                conn,
                tenant_id=payload.tenant_id,
                user_id=user["id"],
                token_hash=new_refresh_hash,
                expires_at=expires_at,
            )
            access_token = create_access_token(
                subject=str(user["id"]),
                tenant_id=payload.tenant_id,
                role=str(user["role"]),
                email=str(user["email"]),
                secret=self._settings.jwt_secret,
                issuer=self._settings.jwt_issuer,
                audience=self._settings.jwt_audience,
                ttl_minutes=self._settings.jwt_access_ttl_minutes,
            )
            await self._audit_repo.insert_log(
                conn,
                tenant_id=payload.tenant_id,
                actor_type="human",
                actor_id=str(user["id"]),
                action="auth.refresh",
                resource_type="user",
                resource_id=str(user["id"]),
                decision="allow",
                correlation_id=correlation_id,
                context_json={"role": user["role"]},
            )
            return {
                "access_token": access_token,
                "refresh_token": new_raw_refresh,
                "token_type": "bearer",
                "expires_in": self._settings.jwt_access_ttl_minutes * 60,
                "user": {
                    "id": user["id"],
                    "tenant_id": user["tenant_id"],
                    "email": user["email"],
                    "role": user["role"],
                    "is_active": user["is_active"],
                    "created_at": user["created_at"],
                },
            }

    async def logout(self, ctx: RequestContext, payload: LogoutRequest) -> dict[str, Any]:
        token_hash = hash_refresh_token(payload.refresh_token)
        async with self._db.transaction(tenant_id=ctx.tenant_id) as conn:
            revoked = await self._auth_repo.revoke_refresh_token(
                conn,
                tenant_id=ctx.tenant_id,
                token_hash=token_hash,
            )
            await self._audit_repo.insert_log(
                conn,
                tenant_id=ctx.tenant_id,
                actor_type=ctx.actor_type.value,
                actor_id=ctx.actor_id,
                action="auth.logout",
                resource_type="user",
                resource_id=ctx.actor_id,
                decision="allow",
                correlation_id=ctx.correlation_id,
                context_json={"revoked": revoked},
            )
        return {"revoked": revoked}

    async def create_user(self, ctx: RequestContext, payload: UserCreateRequest) -> dict[str, Any]:
        require_admin_access(ctx)
        pw_hash = hash_password(payload.password)
        try:
            async with self._db.transaction(tenant_id=ctx.tenant_id) as conn:
                created = await self._auth_repo.create_user(
                    conn,
                    tenant_id=ctx.tenant_id,
                    email=payload.email,
                    password_hash=pw_hash,
                    role=payload.role.value,
                )
                await self._audit_repo.insert_log(
                    conn,
                    tenant_id=ctx.tenant_id,
                    actor_type=ctx.actor_type.value,
                    actor_id=ctx.actor_id,
                    action="auth.user_create",
                    resource_type="user",
                    resource_id=str(created["id"]),
                    decision="allow",
                    correlation_id=ctx.correlation_id,
                    context_json={"email": created["email"], "role": created["role"]},
                )
                return created
        except Exception as exc:
            if getattr(exc, "sqlstate", None) == "23505":
                raise ConflictError("User email already exists for this tenant") from exc
            raise
