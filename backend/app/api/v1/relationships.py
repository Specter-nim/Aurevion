from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request, status

from app.core.security import RequestContext, get_request_context
from app.schemas.common import PaginatedResponse
from app.schemas.relationships import RelationshipCreate, RelationshipResponse

router = APIRouter(prefix="/relationships", tags=["relationships"])


@router.post("", response_model=RelationshipResponse, status_code=status.HTTP_201_CREATED)
async def create_relationship(
    payload: RelationshipCreate,
    request: Request,
    ctx: RequestContext = Depends(get_request_context),
) -> dict[str, Any]:
    return await request.app.state.relationship_service.create_relationship(ctx, payload)


@router.get("", response_model=PaginatedResponse[RelationshipResponse])
async def list_relationships(
    request: Request,
    ctx: RequestContext = Depends(get_request_context),
    source_entity_id: UUID | None = Query(default=None),
    target_entity_id: UUID | None = Query(default=None),
    relation_type: str | None = Query(default=None),
    risk_level: int | None = Query(default=None, ge=0, le=3),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
) -> dict[str, Any]:
    items, total = await request.app.state.relationship_service.list_relationships(
        ctx,
        source_entity_id=source_entity_id,
        target_entity_id=target_entity_id,
        relation_type=relation_type,
        risk_level=risk_level,
        limit=limit,
        offset=offset,
    )
    return {"items": items, "total": total, "limit": limit, "offset": offset}


@router.delete("/{relationship_id}", response_model=RelationshipResponse)
async def delete_relationship(
    relationship_id: UUID,
    request: Request,
    ctx: RequestContext = Depends(get_request_context),
) -> dict[str, Any]:
    return await request.app.state.relationship_service.delete_relationship(ctx, relationship_id)
