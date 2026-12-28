from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request, status

from app.core.security import RequestContext, get_request_context
from app.schemas.agents import (
    AgentDraftResponse,
    DraftApproveRequest,
    DraftRejectRequest,
    KycInvestigateRequest,
    KycInvestigateResponse,
)
from app.schemas.common import PaginatedResponse

router = APIRouter(tags=["agents"])


@router.post(
    "/agents/kyc/investigate",
    response_model=KycInvestigateResponse,
    status_code=status.HTTP_201_CREATED,
)
async def investigate_kyc(
    payload: KycInvestigateRequest,
    request: Request,
    ctx: RequestContext = Depends(get_request_context),
) -> dict[str, Any]:
    return await request.app.state.agent_service.investigate_kyc(ctx, payload)


@router.get("/agent-drafts", response_model=PaginatedResponse[AgentDraftResponse])
async def list_agent_drafts(
    request: Request,
    ctx: RequestContext = Depends(get_request_context),
    draft_status: str | None = Query(default=None, alias="status"),
    draft_type: str | None = Query(default=None),
    case_id: UUID | None = Query(default=None),
    entity_id: UUID | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
) -> dict[str, Any]:
    items, total = await request.app.state.agent_draft_service.list_drafts(
        ctx,
        status=draft_status,
        draft_type=draft_type,
        case_id=case_id,
        entity_id=entity_id,
        limit=limit,
        offset=offset,
    )
    return {"items": items, "total": total, "limit": limit, "offset": offset}


@router.get("/agent-drafts/{draft_id}", response_model=AgentDraftResponse)
async def get_agent_draft(
    draft_id: UUID,
    request: Request,
    ctx: RequestContext = Depends(get_request_context),
) -> dict[str, Any]:
    return await request.app.state.agent_draft_service.get_draft(ctx, draft_id)


@router.post("/agent-drafts/{draft_id}/approve", response_model=AgentDraftResponse)
async def approve_agent_draft(
    draft_id: UUID,
    payload: DraftApproveRequest,
    request: Request,
    ctx: RequestContext = Depends(get_request_context),
) -> dict[str, Any]:
    return await request.app.state.agent_draft_service.approve_draft(ctx, draft_id, payload)


@router.post("/agent-drafts/{draft_id}/reject", response_model=AgentDraftResponse)
async def reject_agent_draft(
    draft_id: UUID,
    payload: DraftRejectRequest,
    request: Request,
    ctx: RequestContext = Depends(get_request_context),
) -> dict[str, Any]:
    return await request.app.state.agent_draft_service.reject_draft(ctx, draft_id, payload)
