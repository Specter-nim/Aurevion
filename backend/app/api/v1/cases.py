from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request, status

from app.core.security import RequestContext, get_request_context
from app.schemas.cases import (
    CaseCreate,
    CaseEntityLinkRequest,
    CaseEntityResponse,
    CaseResponse,
    CaseUpdate,
)
from app.schemas.common import PaginatedResponse

router = APIRouter(prefix="/cases", tags=["cases"])


@router.post("", response_model=CaseResponse, status_code=status.HTTP_201_CREATED)
async def create_case(
    payload: CaseCreate,
    request: Request,
    ctx: RequestContext = Depends(get_request_context),
) -> dict[str, Any]:
    return await request.app.state.case_service.create_case(ctx, payload)


@router.get("", response_model=PaginatedResponse[CaseResponse])
async def list_cases(
    request: Request,
    ctx: RequestContext = Depends(get_request_context),
    case_status: str | None = Query(default=None, alias="status"),
    priority: int | None = Query(default=None, ge=0, le=3),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
) -> dict[str, Any]:
    items, total = await request.app.state.case_service.list_cases(
        ctx,
        status=case_status,
        priority=priority,
        limit=limit,
        offset=offset,
    )
    return {"items": items, "total": total, "limit": limit, "offset": offset}


@router.get("/{case_id}", response_model=CaseResponse)
async def get_case(
    case_id: UUID,
    request: Request,
    ctx: RequestContext = Depends(get_request_context),
) -> dict[str, Any]:
    return await request.app.state.case_service.get_case(ctx, case_id)


@router.patch("/{case_id}", response_model=CaseResponse)
async def update_case(
    case_id: UUID,
    payload: CaseUpdate,
    request: Request,
    ctx: RequestContext = Depends(get_request_context),
) -> dict[str, Any]:
    return await request.app.state.case_service.update_case(ctx, case_id, payload)


@router.post(
    "/{case_id}/entities",
    response_model=CaseEntityResponse,
    status_code=status.HTTP_201_CREATED,
)
async def link_entity_to_case(
    case_id: UUID,
    payload: CaseEntityLinkRequest,
    request: Request,
    ctx: RequestContext = Depends(get_request_context),
) -> dict[str, Any]:
    return await request.app.state.case_service.link_entity(ctx, case_id, payload)


@router.delete("/{case_id}/entities/{entity_id}")
async def unlink_entity_from_case(
    case_id: UUID,
    entity_id: UUID,
    request: Request,
    ctx: RequestContext = Depends(get_request_context),
) -> dict[str, Any]:
    return await request.app.state.case_service.unlink_entity(ctx, case_id, entity_id)
