import json
from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request, status

from app.core.errors import BadRequestError
from app.core.security import RequestContext, get_request_context
from app.schemas.common import PaginatedResponse
from app.schemas.entities import EntityCreate, EntityResponse, EntityUpdate

router = APIRouter(prefix="/entities", tags=["entities"])


@router.post("", response_model=EntityResponse, status_code=status.HTTP_201_CREATED)
async def create_entity(
    payload: EntityCreate,
    request: Request,
    ctx: RequestContext = Depends(get_request_context),
) -> dict[str, Any]:
    return await request.app.state.entity_service.create_entity(ctx, payload)


@router.get("", response_model=PaginatedResponse[EntityResponse])
async def list_entities(
    request: Request,
    ctx: RequestContext = Depends(get_request_context),
    entity_type: str | None = Query(default=None),
    risk_level: int | None = Query(default=None, ge=0, le=3),
    entity_status: str | None = Query(default=None, alias="status"),
    attributes_filter: str | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
) -> dict[str, Any]:
    parsed_attrs: dict[str, Any] | None = None
    if attributes_filter:
        try:
            loaded = json.loads(attributes_filter)
        except json.JSONDecodeError as exc:
            raise BadRequestError("attributes_filter must be a valid JSON object") from exc
        if not isinstance(loaded, dict):
            raise BadRequestError("attributes_filter must be a JSON object")
        parsed_attrs = loaded

    items, total = await request.app.state.entity_service.list_entities(
        ctx,
        entity_type=entity_type,
        risk_level=risk_level,
        status=entity_status,
        attributes_filter=parsed_attrs,
        limit=limit,
        offset=offset,
    )
    return {"items": items, "total": total, "limit": limit, "offset": offset}


@router.get("/{entity_id}", response_model=EntityResponse)
async def get_entity(
    entity_id: UUID,
    request: Request,
    ctx: RequestContext = Depends(get_request_context),
) -> dict[str, Any]:
    return await request.app.state.entity_service.get_entity(ctx, entity_id)


@router.patch("/{entity_id}", response_model=EntityResponse)
async def update_entity(
    entity_id: UUID,
    payload: EntityUpdate,
    request: Request,
    ctx: RequestContext = Depends(get_request_context),
) -> dict[str, Any]:
    return await request.app.state.entity_service.update_entity(ctx, entity_id, payload)


@router.delete("/{entity_id}", response_model=EntityResponse)
async def delete_entity(
    entity_id: UUID,
    request: Request,
    ctx: RequestContext = Depends(get_request_context),
) -> dict[str, Any]:
    return await request.app.state.entity_service.delete_entity(ctx, entity_id)
