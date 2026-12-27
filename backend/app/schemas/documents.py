from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field

from app.domain.models import DocumentLanguage


class DocumentCreate(BaseModel):
    title: str = Field(min_length=1, max_length=500)
    source_uri: str | None = None
    sha256_hash: str | None = Field(default=None, min_length=64, max_length=64)
    language: DocumentLanguage = DocumentLanguage.SPANISH
    content: str = Field(min_length=1)
    metadata: dict[str, Any] = Field(default_factory=dict)
    classification_level: int = Field(default=2, ge=0, le=3)
    acl_tags: list[str] = Field(default_factory=list)


class DocumentResponse(BaseModel):
    id: UUID
    tenant_id: UUID
    title: str
    source_uri: str | None = None
    sha256_hash: str
    language: DocumentLanguage
    content: str
    metadata: dict[str, Any]
    classification_level: int
    acl_tags: list[str]
    created_at: datetime
    updated_at: datetime
    deleted_at: datetime | None = None
