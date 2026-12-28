from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field

from app.domain.models import DraftStatus, DraftType


class KycInvestigateRequest(BaseModel):
    entity_id: UUID
    case_id: UUID | None = None
    query: str | None = Field(default=None, min_length=1, max_length=1000)
    max_depth: int = Field(default=3, ge=1, le=3)
    draft_type: DraftType = DraftType.RISK_SUMMARY


class AgentDraftResponse(BaseModel):
    id: UUID
    tenant_id: UUID
    case_id: UUID | None = None
    draft_type: DraftType
    payload: dict[str, Any]
    evidence_ids: list[UUID]
    status: DraftStatus
    requested_by: str
    reviewed_by: str | None = None
    reviewed_at: datetime | None = None
    created_at: datetime


class KycInvestigateResponse(BaseModel):
    draft: AgentDraftResponse
    tool_calls: list[dict[str, Any]]
    injection_warnings: list[str]
    provider: str
    model_name: str
    elapsed_ms: float = Field(ge=0.0)


class DraftApproveRequest(BaseModel):
    apply_changes: bool = True
    review_note: str | None = Field(default=None, max_length=500)


class DraftRejectRequest(BaseModel):
    reason: str = Field(min_length=3, max_length=500)
