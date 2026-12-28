from typing import Any
from uuid import UUID

from app.core.security import RequestContext
from app.providers.embeddings import DeterministicHashEmbeddingProvider, EmbeddingProvider
from app.repositories.search_repository import SearchRepository
from app.schemas.search import FtsSearchRequest, HybridSearchRequest, SemanticSearchRequest


def fuse_rrf(
    fts_items: list[dict[str, Any]],
    semantic_items: list[dict[str, Any]],
    *,
    k: int = 60,
    fts_weight: float = 1.0,
    semantic_weight: float = 1.0,
    limit: int = 10,
) -> list[dict[str, Any]]:
    merged: dict[UUID, dict[str, Any]] = {}

    for rank, item in enumerate(fts_items, start=1):
        doc_id = item["document_id"]
        entry = merged.setdefault(
            doc_id,
            {
                "document_id": doc_id,
                "title": item["title"],
                "language": item["language"],
                "classification_level": item["classification_level"],
                "source_uri": item.get("source_uri"),
                "metadata": item.get("metadata") or {},
                "snippet": item.get("snippet") or "",
                "fts_score": None,
                "vector_score": None,
                "rrf_score": 0.0,
                "matched_modes": [],
                "created_at": item.get("created_at"),
            },
        )
        entry["fts_score"] = float(item["fts_score"])
        entry["rrf_score"] += fts_weight / (k + rank)
        if "fts" not in entry["matched_modes"]:
            entry["matched_modes"].append("fts")

    for rank, item in enumerate(semantic_items, start=1):
        doc_id = item["document_id"]
        entry = merged.setdefault(
            doc_id,
            {
                "document_id": doc_id,
                "title": item["title"],
                "language": item["language"],
                "classification_level": item["classification_level"],
                "source_uri": item.get("source_uri"),
                "metadata": item.get("metadata") or {},
                "snippet": item.get("snippet") or "",
                "fts_score": None,
                "vector_score": None,
                "rrf_score": 0.0,
                "matched_modes": [],
                "created_at": item.get("created_at"),
            },
        )
        entry["vector_score"] = float(item["vector_score"])
        entry["rrf_score"] += semantic_weight / (k + rank)
        if "semantic" not in entry["matched_modes"]:
            entry["matched_modes"].append("semantic")

    ranked = sorted(
        merged.values(),
        key=lambda row: (
            row["rrf_score"],
            row["vector_score"] if row["vector_score"] is not None else -1.0,
            row["fts_score"] if row["fts_score"] is not None else -1.0,
        ),
        reverse=True,
    )
    for row in ranked:
        row["rrf_score"] = round(float(row["rrf_score"]), 8)
    return ranked[:limit]


class SearchService:
    def __init__(
        self,
        db: Any,
        search_repo: SearchRepository | None = None,
        provider: EmbeddingProvider | None = None,
    ) -> None:
        self._db = db
        self._search_repo = search_repo or SearchRepository()
        self._provider = provider or DeterministicHashEmbeddingProvider()

    async def search_fts(self, ctx: RequestContext, payload: FtsSearchRequest) -> dict[str, Any]:
        async with self._db.connection(tenant_id=ctx.tenant_id) as conn:
            raw_items = await self._search_repo.search_fts(
                conn,
                tenant_id=ctx.tenant_id,
                query=payload.query,
                lang=payload.lang.value,
                classification_level=payload.classification_level,
                entity_id=payload.entity_id,
                limit=payload.limit,
            )
        items = [
            {
                "document_id": row["document_id"],
                "title": row["title"],
                "language": row["language"],
                "classification_level": row["classification_level"],
                "source_uri": row.get("source_uri"),
                "metadata": row.get("metadata") or {},
                "snippet": row.get("snippet") or "",
                "fts_score": float(row["fts_score"]),
                "vector_score": None,
                "rrf_score": None,
                "matched_modes": ["fts"],
                "created_at": row.get("created_at"),
            }
            for row in raw_items
        ]
        return {"query": payload.query, "total": len(items), "items": items}

    async def search_semantic(
        self,
        ctx: RequestContext,
        payload: SemanticSearchRequest,
    ) -> dict[str, Any]:
        query_vector = (
            payload.query_vector
            if payload.query_vector is not None
            else await self._provider.embed_text(payload.query or "")
        )
        async with self._db.transaction(tenant_id=ctx.tenant_id) as conn:
            raw_items = await self._search_repo.search_semantic(
                conn,
                tenant_id=ctx.tenant_id,
                query_vector=query_vector,
                lang=payload.lang.value,
                classification_level=payload.classification_level,
                entity_id=payload.entity_id,
                model_name=payload.model_name,
                ef_search=payload.ef_search,
                limit=payload.limit,
            )
        items = [
            {
                "document_id": row["document_id"],
                "title": row["title"],
                "language": row["language"],
                "classification_level": row["classification_level"],
                "source_uri": row.get("source_uri"),
                "metadata": row.get("metadata") or {},
                "snippet": row.get("snippet") or "",
                "fts_score": None,
                "vector_score": float(row["vector_score"]),
                "rrf_score": None,
                "matched_modes": ["semantic"],
                "created_at": row.get("created_at"),
            }
            for row in raw_items
        ]
        return {
            "query": payload.query,
            "total": len(items),
            "ef_search": payload.ef_search,
            "items": items,
        }

    async def search_hybrid(
        self,
        ctx: RequestContext,
        payload: HybridSearchRequest,
    ) -> dict[str, Any]:
        query_vector = (
            payload.query_vector
            if payload.query_vector is not None
            else await self._provider.embed_text(payload.query)
        )
        candidate_limit = min(max(payload.limit * 3, 20), 150)
        async with self._db.transaction(tenant_id=ctx.tenant_id) as conn:
            fts_items = await self._search_repo.search_fts(
                conn,
                tenant_id=ctx.tenant_id,
                query=payload.query,
                lang=payload.lang.value,
                classification_level=payload.classification_level,
                entity_id=payload.entity_id,
                limit=candidate_limit,
            )
            semantic_items = await self._search_repo.search_semantic(
                conn,
                tenant_id=ctx.tenant_id,
                query_vector=query_vector,
                lang=payload.lang.value,
                classification_level=payload.classification_level,
                entity_id=payload.entity_id,
                model_name=payload.model_name,
                ef_search=payload.ef_search,
                limit=candidate_limit,
            )

        fused = fuse_rrf(
            fts_items,
            semantic_items,
            k=payload.rrf_k,
            fts_weight=payload.fts_weight,
            semantic_weight=payload.semantic_weight,
            limit=payload.limit,
        )
        return {
            "query": payload.query,
            "total": len(fused),
            "ef_search": payload.ef_search,
            "rrf_k": payload.rrf_k,
            "items": fused,
        }
