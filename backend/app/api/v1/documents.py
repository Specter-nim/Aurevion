from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request, status

from app.core.security import RequestContext, get_request_context
from app.schemas.common import PaginatedResponse
from app.schemas.documents import DocumentCreate, DocumentResponse
from app.schemas.embeddings import DocumentEmbeddingCreate, DocumentEmbeddingResponse

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("", response_model=DocumentResponse, status_code=status.HTTP_201_CREATED)
async def ingest_document(
    payload: DocumentCreate,
    request: Request,
    ctx: RequestContext = Depends(get_request_context),
) -> dict[str, Any]:
    return await request.app.state.document_service.ingest_document(ctx, payload)


@router.get("", response_model=PaginatedResponse[DocumentResponse])
async def list_documents(
    request: Request,
    ctx: RequestContext = Depends(get_request_context),
    language: str | None = Query(default=None),
    classification_level: int | None = Query(default=None, ge=0, le=3),
    q: str | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
) -> dict[str, Any]:
    items, total = await request.app.state.document_service.list_documents(
        ctx,
        language=language,
        classification_level=classification_level,
        search_query=q,
        limit=limit,
        offset=offset,
    )
    return {"items": items, "total": total, "limit": limit, "offset": offset}


@router.get("/{document_id}", response_model=DocumentResponse)
async def get_document(
    document_id: UUID,
    request: Request,
    ctx: RequestContext = Depends(get_request_context),
) -> dict[str, Any]:
    return await request.app.state.document_service.get_document(ctx, document_id)


@router.post(
    "/{document_id}/embeddings",
    response_model=DocumentEmbeddingResponse,
    status_code=status.HTTP_201_CREATED,
)
async def upsert_document_embedding(
    document_id: UUID,
    payload: DocumentEmbeddingCreate,
    request: Request,
    ctx: RequestContext = Depends(get_request_context),
) -> dict[str, Any]:
    return await request.app.state.embedding_service.upsert_document_embedding(
        ctx,
        document_id,
        payload,
    )


@router.get(
    "/{document_id}/embeddings",
    response_model=list[DocumentEmbeddingResponse],
)
async def list_document_embeddings(
    document_id: UUID,
    request: Request,
    ctx: RequestContext = Depends(get_request_context),
    model_name: str | None = Query(default=None),
) -> list[dict[str, Any]]:
    return await request.app.state.embedding_service.list_document_embeddings(
        ctx,
        document_id,
        model_name=model_name,
    )
