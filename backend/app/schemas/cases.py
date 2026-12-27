from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from app.domain.models import CaseStatus


class CaseCreate(BaseModel):
    case_code: str = Field(min_length=2, max_length=64)
    title: str = Field(min_length=2, max_length=255)
    description: str = Field(default="")
    priority: int = Field(default=1, ge=0, le=3)
    classification_level: int = Field(default=2, ge=0, le=3)
    acl_tags: list[str] = Field(default_factory=list)


class CaseUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=2, max_length=255)
    description: str | None = None
    status: CaseStatus | None = None
    priority: int | None = Field(default=None, ge=0, le=3)
    classification_level: int | None = Field(default=None, ge=0, le=3)
    acl_tags: list[str] | None = None


class CaseResponse(BaseModel):
    id: UUID
    tenant_id: UUID
    case_code: str
    title: str
    description: str
    status: CaseStatus
    priority: int
    classification_level: int
    acl_tags: list[str]
    created_by: str
    created_at: datetime
    updated_at: datetime
    deleted_at: datetime | None = None


class CaseEntityLinkRequest(BaseModel):
    entity_id: UUID
    role_in_case: str = Field(default="subject", min_length=2, max_length=64)


class CaseEntityResponse(BaseModel):
    tenant_id: UUID
    case_id: UUID
    entity_id: UUID
    role_in_case: str
    added_at: datetime
