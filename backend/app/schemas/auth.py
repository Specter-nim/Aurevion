from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from app.core.security import ActorRole


class LoginRequest(BaseModel):
    tenant_id: UUID
    email: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=8, max_length=256)


class RefreshRequest(BaseModel):
    tenant_id: UUID
    refresh_token: str = Field(min_length=20, max_length=512)


class LogoutRequest(BaseModel):
    refresh_token: str = Field(min_length=20, max_length=512)


class UserCreateRequest(BaseModel):
    email: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=8, max_length=256)
    role: ActorRole = ActorRole.ANALYST


class UserResponse(BaseModel):
    id: UUID
    tenant_id: UUID
    email: str
    role: ActorRole
    is_active: bool
    created_at: datetime


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserResponse


class MeResponse(BaseModel):
    actor_id: str
    tenant_id: UUID
    role: ActorRole
    email: str | None = None
    auth_method: str
