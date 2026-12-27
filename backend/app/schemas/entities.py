from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field

from app.domain.models import EntityType


class EntityCreate(BaseModel):
    entity_type: EntityType
    canonical_name: str = Field(min_length=1, max_length=500)
    risk_level: int = Field(default=0, ge=0, le=3)
    classification_level: int = Field(default=2, ge=0, le=3)
    acl_tags: list[str] = Field(default_factory=list)
    attributes: dict[str, Any] = Field(default_factory=dict)


class EntityUpdate(BaseModel):
    canonical_name: str | None = Field(default=None, min_length=1, max_length=500)
    risk_level: int | None = Field(default=None, ge=0, le=3)
    status: str | None = Field(default=None, pattern="^(active|archived|merged)$")
    classification_level: int | None = Field(default=None, ge=0, le=3)
    acl_tags: list[str] | None = None
    attributes: dict[str, Any] | None = None


class EntityResponse(BaseModel):
    id: UUID
    tenant_id: UUID
    entity_type: EntityType
    canonical_name: str
    risk_level: int
    status: str
    classification_level: int
    acl_tags: list[str]
    attributes: dict[str, Any]
    version: int
    created_at: datetime
    updated_at: datetime
    deleted_at: datetime | None = None
