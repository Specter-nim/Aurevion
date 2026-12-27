from datetime import datetime
from decimal import Decimal
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field, model_validator


class RelationshipCreate(BaseModel):
    source_entity_id: UUID
    target_entity_id: UUID
    relation_type: str = Field(min_length=2, max_length=64)
    weight: Decimal = Field(default=Decimal("1.000"), ge=Decimal("0.000"), le=Decimal("1.000"))
    confidence: Decimal = Field(default=Decimal("1.000"), ge=Decimal("0.000"), le=Decimal("1.000"))
    risk_level: int = Field(default=0, ge=0, le=3)
    valid_from: datetime | None = None
    valid_to: datetime | None = None
    evidence_document_id: UUID | None = None
    attributes: dict[str, Any] = Field(default_factory=dict)
    classification_level: int = Field(default=2, ge=0, le=3)
    acl_tags: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def validate_bounds(self) -> "RelationshipCreate":
        if self.source_entity_id == self.target_entity_id:
            raise ValueError("source_entity_id and target_entity_id must differ")
        if self.valid_from and self.valid_to and self.valid_to < self.valid_from:
            raise ValueError("valid_to must be greater than or equal to valid_from")
        return self


class RelationshipResponse(BaseModel):
    id: UUID
    tenant_id: UUID
    source_entity_id: UUID
    target_entity_id: UUID
    relation_type: str
    weight: Decimal
    confidence: Decimal
    risk_level: int
    valid_from: datetime | None = None
    valid_to: datetime | None = None
    evidence_document_id: UUID | None = None
    attributes: dict[str, Any]
    classification_level: int
    acl_tags: list[str]
    created_at: datetime
    updated_at: datetime
    deleted_at: datetime | None = None
