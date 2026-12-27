from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field, model_validator


class DocumentEmbeddingCreate(BaseModel):
    chunk_index: int = Field(default=0, ge=0)
    chunk_text: str | None = Field(default=None, min_length=1)
    source_locator: dict[str, Any] = Field(default_factory=dict)
    model_name: str | None = Field(default=None, min_length=2, max_length=128)
    model_version: str = Field(default="v1", min_length=1, max_length=64)
    embedding: list[float] | None = None

    @model_validator(mode="after")
    def validate_embedding_dims(self) -> "DocumentEmbeddingCreate":
        if self.embedding is not None and len(self.embedding) != 768:
            raise ValueError("embedding must contain exactly 768 dimensions")
        return self


class DocumentEmbeddingResponse(BaseModel):
    id: UUID
    tenant_id: UUID
    document_id: UUID
    chunk_index: int
    chunk_text: str
    source_locator: dict[str, Any]
    model_name: str
    model_version: str
    dimensions: int = 768
    classification_level: int
    acl_tags: list[str]
    created_at: datetime
