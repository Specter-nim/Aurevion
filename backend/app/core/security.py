from enum import Enum
from uuid import UUID, uuid4

from fastapi import Header, Request
from pydantic import BaseModel

from app.core.auth import decode_access_token
from app.core.config import get_settings
from app.core.errors import BadRequestError, ForbiddenError, UnauthorizedError
from app.domain.models import ActorType


class ActorRole(str, Enum):
    ADMIN = "admin"
    SYSTEM_ADMIN = "system_admin"
    DATA_STEWARD = "data_steward"
    ANALYST_LEAD = "analyst_lead"
    ANALYST = "analyst"
    REVIEWER = "reviewer"
    VIEWER = "viewer"
    AUDITOR_VIEWER = "auditor_viewer"


WRITE_ROLES = {
    ActorRole.ADMIN,
    ActorRole.SYSTEM_ADMIN,
    ActorRole.DATA_STEWARD,
    ActorRole.ANALYST_LEAD,
    ActorRole.ANALYST,
    ActorRole.REVIEWER,
}

APPROVAL_ROLES = {
    ActorRole.ADMIN,
    ActorRole.SYSTEM_ADMIN,
    ActorRole.REVIEWER,
    ActorRole.ANALYST_LEAD,
}

ADMIN_ROLES = {
    ActorRole.ADMIN,
    ActorRole.SYSTEM_ADMIN,
}


class RequestContext(BaseModel):
    tenant_id: UUID
    actor_id: str
    actor_role: ActorRole
    actor_type: ActorType = ActorType.HUMAN
    correlation_id: str
    email: str | None = None
    auth_method: str = "dev_headers"


def get_request_context(
    request: Request,
    authorization: str | None = Header(default=None, alias="Authorization"),
    x_tenant_id: str | None = Header(default=None, alias="X-Tenant-Id"),
    x_actor_id: str | None = Header(default=None, alias="X-Actor-Id"),
    x_actor_role: str | None = Header(default=None, alias="X-Actor-Role"),
    x_correlation_id: str | None = Header(default=None, alias="X-Correlation-Id"),
) -> RequestContext:
    settings = getattr(request.app.state, "settings", None) or get_settings()
    correlation_id = (x_correlation_id or "").strip() or str(uuid4())

    if authorization and authorization.lower().startswith("bearer "):
        token = authorization[7:].strip()
        if not token:
            raise UnauthorizedError("Empty bearer token")
        claims = decode_access_token(
            token,
            secret=settings.jwt_secret,
            issuer=settings.jwt_issuer,
            audience=settings.jwt_audience,
        )
        try:
            tenant_id = UUID(str(claims["tenant_id"]))
            actor_role = ActorRole(str(claims["role"]))
        except ValueError as exc:
            raise UnauthorizedError("Invalid token claims") from exc
        return RequestContext(
            tenant_id=tenant_id,
            actor_id=str(claims["sub"]),
            actor_role=actor_role,
            actor_type=ActorType.HUMAN,
            correlation_id=correlation_id,
            email=claims.get("email"),
            auth_method="jwt",
        )

    if settings.env == "production" or not settings.allow_dev_headers:
        raise UnauthorizedError("Bearer JWT authentication is required")

    allow_fallback = settings.env != "production" and settings.allow_local_dev_auth_fallback

    if not x_tenant_id:
        raise BadRequestError("Missing required header X-Tenant-Id")
    try:
        tenant_id = UUID(x_tenant_id)
    except ValueError as exc:
        raise BadRequestError("Invalid UUID format for X-Tenant-Id") from exc

    actor_id = (x_actor_id or "").strip()
    if not actor_id:
        if allow_fallback:
            actor_id = "local_dev_analyst"
        else:
            raise BadRequestError("Missing required header X-Actor-Id")

    raw_role = (x_actor_role or "").strip()
    if not raw_role:
        if allow_fallback:
            actor_role = ActorRole.ANALYST
        else:
            raise BadRequestError("Missing required header X-Actor-Role")
    else:
        try:
            actor_role = ActorRole(raw_role)
        except ValueError as exc:
            raise BadRequestError("Invalid value for X-Actor-Role") from exc

    return RequestContext(
        tenant_id=tenant_id,
        actor_id=actor_id,
        actor_role=actor_role,
        actor_type=ActorType.HUMAN,
        correlation_id=correlation_id,
        auth_method="dev_headers",
    )


def require_write_access(ctx: RequestContext) -> None:
    if ctx.actor_role not in WRITE_ROLES:
        raise ForbiddenError("Current role does not have write permissions")


def require_approval_access(ctx: RequestContext) -> None:
    if ctx.actor_role not in APPROVAL_ROLES:
        raise ForbiddenError("Current role does not have approval permissions")


def require_admin_access(ctx: RequestContext) -> None:
    if ctx.actor_role not in ADMIN_ROLES:
        raise ForbiddenError("Admin role required")
