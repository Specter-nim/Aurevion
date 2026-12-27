from datetime import datetime, timezone
from decimal import Decimal
from enum import Enum
from typing import Any
from uuid import UUID, uuid4

from pydantic import BaseModel, Field, model_validator


class EntityType(str, Enum):
    ORGANIZATION = "organization"
    SUPPLIER = "supplier"
    PERSON = "person"
    BENEFICIAL_OWNER = "beneficial_owner"
    CONTRACT = "contract"
    ACCOUNT = "account"
    LOCATION = "location"
    INCIDENT = "incident"


class DocumentLanguage(str, Enum):
    SPANISH = "spanish"
    ENGLISH = "english"


class CaseStatus(str, Enum):
    OPEN = "open"
    IN_REVIEW = "in_review"
    CLOSED = "closed"
    ARCHIVED = "archived"


class DraftType(str, Enum):
    ENTITY = "entity"
    RELATIONSHIP = "relationship"
    CASE_NOTE = "case_note"
    RISK_SUMMARY = "risk_summary"


class DraftStatus(str, Enum):
    PENDING_APPROVAL = "pending_approval"
    APPROVED = "approved"
    REJECTED = "rejected"


class ActorType(str, Enum):
    HUMAN = "human"
    AI_AGENT = "ai_agent"
    SERVICE = "service"


class AuditDecision(str, Enum):
    ALLOW = "allow"
    DENY = "deny"


class Tenant(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    slug: str = Field(min_length=2, max_length=64)
    name: str = Field(min_length=2, max_length=200)
    status: str = Field(default="active")
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class Entity(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    tenant_id: UUID
    entity_type: EntityType
    canonical_name: str = Field(min_length=1, max_length=500)
    risk_level: int = Field(default=0, ge=0, le=3)
    status: str = Field(default="active")
    classification_level: int = Field(default=2, ge=0, le=3)
    acl_tags: list[str] = Field(default_factory=list)
    attributes: dict[str, Any] = Field(default_factory=dict)
    version: int = Field(default=1, ge=1)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    deleted_at: datetime | None = None


class EntityRelationship(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    tenant_id: UUID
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
    def validate_relationship_bounds(self) -> "EntityRelationship":
        if self.source_entity_id == self.target_entity_id:
            raise ValueError("source_entity_id and target_entity_id must differ")
        if self.valid_from and self.valid_to and self.valid_to < self.valid_from:
            raise ValueError("valid_to must be greater than or equal to valid_from")
        return self


class Document(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    tenant_id: UUID
    title: str = Field(min_length=1, max_length=500)
    source_uri: str | None = None
    sha256_hash: str = Field(min_length=64, max_length=64)
    language: DocumentLanguage = DocumentLanguage.SPANISH
    content: str = Field(min_length=1)
    metadata: dict[str, Any] = Field(default_factory=dict)
    classification_level: int = Field(default=2, ge=0, le=3)
    acl_tags: list[str] = Field(default_factory=list)


class DocumentEmbedding(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    tenant_id: UUID
    document_id: UUID
    chunk_index: int = Field(ge=0)
    chunk_text: str = Field(min_length=1)
    model_name: str = Field(default="nomic-embed-text", min_length=2, max_length=128)
    model_version: str = Field(default="v1", min_length=1, max_length=64)
    embedding: list[float]

    @model_validator(mode="after")
    def validate_dimensions(self) -> "DocumentEmbedding":
        if len(self.embedding) != 768:
            raise ValueError("embedding must contain exactly 768 dimensions")
        return self


class InvestigationCase(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    tenant_id: UUID
    case_code: str = Field(min_length=2, max_length=64)
    title: str = Field(min_length=2, max_length=255)
    description: str = Field(default="")
    status: CaseStatus = CaseStatus.OPEN
    priority: int = Field(default=1, ge=0, le=3)
    classification_level: int = Field(default=2, ge=0, le=3)
    acl_tags: list[str] = Field(default_factory=list)
    created_by: str = Field(min_length=1, max_length=128)


class AgentDraft(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    tenant_id: UUID
    case_id: UUID | None = None
    draft_type: DraftType
    payload: dict[str, Any]
    evidence_ids: list[UUID] = Field(min_length=1)
    status: DraftStatus = DraftStatus.PENDING_APPROVAL
    requested_by: str = Field(min_length=1, max_length=128)
    reviewed_by: str | None = None
    reviewed_at: datetime | None = None


class AuditLog(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    tenant_id: UUID
    actor_type: ActorType
    actor_id: str = Field(min_length=1, max_length=128)
    delegated_by_user_id: str | None = None
    action: str = Field(min_length=2, max_length=128)
    resource_type: str = Field(min_length=2, max_length=64)
    resource_id: str | None = None
    decision: AuditDecision
    correlation_id: str | None = None
    context_json: dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
