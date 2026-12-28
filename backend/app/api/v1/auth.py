from typing import Any
from uuid import uuid4

from fastapi import APIRouter, Depends, Header, Request, status

from app.core.security import RequestContext, get_request_context
from app.schemas.auth import (
    LoginRequest,
    LogoutRequest,
    MeResponse,
    RefreshRequest,
    TokenResponse,
    UserCreateRequest,
    UserResponse,
)

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=TokenResponse)
async def login(
    payload: LoginRequest,
    request: Request,
    x_correlation_id: str | None = Header(default=None, alias="X-Correlation-Id"),
) -> dict[str, Any]:
    client_ip = request.client.host if request.client else "unknown"
    correlation_id = (x_correlation_id or "").strip() or str(uuid4())
    return await request.app.state.auth_service.login(
        payload,
        client_ip=client_ip,
        correlation_id=correlation_id,
    )


@router.post("/refresh", response_model=TokenResponse)
async def refresh_token(
    payload: RefreshRequest,
    request: Request,
    x_correlation_id: str | None = Header(default=None, alias="X-Correlation-Id"),
) -> dict[str, Any]:
    correlation_id = (x_correlation_id or "").strip() or str(uuid4())
    return await request.app.state.auth_service.refresh(payload, correlation_id=correlation_id)


@router.post("/logout")
async def logout(
    payload: LogoutRequest,
    request: Request,
    ctx: RequestContext = Depends(get_request_context),
) -> dict[str, Any]:
    return await request.app.state.auth_service.logout(ctx, payload)


@router.get("/me", response_model=MeResponse)
async def get_me(ctx: RequestContext = Depends(get_request_context)) -> dict[str, Any]:
    return {
        "actor_id": ctx.actor_id,
        "tenant_id": ctx.tenant_id,
        "role": ctx.actor_role,
        "email": ctx.email,
        "auth_method": ctx.auth_method,
    }


@router.post("/users", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(
    payload: UserCreateRequest,
    request: Request,
    ctx: RequestContext = Depends(get_request_context),
) -> dict[str, Any]:
    return await request.app.state.auth_service.create_user(ctx, payload)
