from typing import Any

from fastapi import APIRouter, Depends, Query, Request

from app.core.security import RequestContext, get_request_context
from app.schemas.audit import AuditLogResponse
from app.schemas.common import PaginatedResponse

router = APIRouter(prefix="/audit-logs", tags=["audit"])


@router.get("", response_model=PaginatedResponse[AuditLogResponse])
async def list_audit_logs(
    request: Request,
    ctx: RequestContext = Depends(get_request_context),
    entity_id: str | None = Query(default=None),
    resource_id: str | None = Query(default=None),
    actor_id: str | None = Query(default=None),
    action: str | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
) -> dict[str, Any]:
    target_resource_id = resource_id or entity_id
    items, total = await request.app.state.audit_service.list_audit_logs(
        ctx,
        resource_id=target_resource_id,
        actor_id=actor_id,
        action=action,
        limit=limit,
        offset=offset,
    )
    return {"items": items, "total": total, "limit": limit, "offset": offset}
