from datetime import datetime
from typing import Any
from uuid import UUID

from pydantic import BaseModel

from app.domain.models import ActorType, AuditDecision


class AuditLogResponse(BaseModel):
    id: UUID
    tenant_id: UUID
    actor_type: ActorType
    actor_id: str
    delegated_by_user_id: str | None = None
    action: str
    resource_type: str
    resource_id: str | None = None
    decision: AuditDecision
    correlation_id: str | None = None
    context_json: dict[str, Any]
    created_at: datetime
