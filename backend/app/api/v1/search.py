from typing import Any

from fastapi import APIRouter, Depends, Request

from app.core.security import RequestContext, get_request_context
from app.schemas.search import (
    FtsSearchRequest,
    HybridSearchRequest,
    SearchResponse,
    SemanticSearchRequest,
)

router = APIRouter(prefix="/search", tags=["search"])


@router.post("/fts", response_model=SearchResponse)
async def search_fts(
    payload: FtsSearchRequest,
    request: Request,
    ctx: RequestContext = Depends(get_request_context),
) -> dict[str, Any]:
    return await request.app.state.search_service.search_fts(ctx, payload)


@router.post("/semantic", response_model=SearchResponse)
async def search_semantic(
    payload: SemanticSearchRequest,
    request: Request,
    ctx: RequestContext = Depends(get_request_context),
) -> dict[str, Any]:
    return await request.app.state.search_service.search_semantic(ctx, payload)


@router.post("/hybrid", response_model=SearchResponse)
async def search_hybrid(
    payload: HybridSearchRequest,
    request: Request,
    ctx: RequestContext = Depends(get_request_context),
) -> dict[str, Any]:
    return await request.app.state.search_service.search_hybrid(ctx, payload)
