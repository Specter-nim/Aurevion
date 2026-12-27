from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request

from app.core.security import RequestContext, get_request_context
from app.schemas.graph import (
    GraphTraverseRequest,
    GraphTraverseResponse,
    TraversalDirection,
)

router = APIRouter(prefix="/graph", tags=["graph"])


@router.post("/traverse", response_model=GraphTraverseResponse)
async def traverse_graph(
    payload: GraphTraverseRequest,
    request: Request,
    ctx: RequestContext = Depends(get_request_context),
) -> dict[str, Any]:
    return await request.app.state.graph_service.traverse(ctx, payload)


@router.get("/entities/{entity_id}/neighborhood", response_model=GraphTraverseResponse)
async def entity_neighborhood(
    entity_id: UUID,
    request: Request,
    ctx: RequestContext = Depends(get_request_context),
    direction: TraversalDirection = Query(default=TraversalDirection.BOTH),
    max_nodes: int = Query(default=100, ge=1, le=500),
) -> dict[str, Any]:
    return await request.app.state.graph_service.neighborhood(
        ctx,
        entity_id,
        direction=direction,
        max_nodes=max_nodes,
    )
