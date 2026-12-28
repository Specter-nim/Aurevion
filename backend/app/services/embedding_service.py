from typing import Any
from uuid import UUID

from app.core.errors import NotFoundError
from app.core.security import RequestContext, require_write_access
from app.providers.embeddings import DeterministicHashEmbeddingProvider, EmbeddingProvider
from app.repositories.audit_repository import AuditRepository
from app.repositories.document_repository import DocumentRepository
from app.repositories.embedding_repository import EmbeddingRepository
from app.schemas.embeddings import DocumentEmbeddingCreate


class EmbeddingService:
    def __init__(
        self,
        db: Any,
        embedding_repo: EmbeddingRepository | None = None,
        document_repo: DocumentRepository | None = None,
        audit_repo: AuditRepository | None = None,
        provider: EmbeddingProvider | None = None,
    ) -> None:
        self._db = db
        self._embedding_repo = embedding_repo or EmbeddingRepository()
        self._document_repo = document_repo or DocumentRepository()
        self._audit_repo = audit_repo or AuditRepository()
        self._provider = provider or DeterministicHashEmbeddingProvider()

    @property
    def provider(self) -> EmbeddingProvider:
        return self._provider

    async def upsert_document_embedding(
        self,
        ctx: RequestContext,
        document_id: UUID,
        payload: DocumentEmbeddingCreate,
    ) -> dict[str, Any]:
        require_write_access(ctx)
        async with self._db.transaction(tenant_id=ctx.tenant_id) as conn:
            doc = await self._document_repo.get_by_id(
                conn,
                tenant_id=ctx.tenant_id,
                document_id=document_id,
            )
            if doc is None:
                raise NotFoundError("Document not found for active tenant")

            chunk_text = payload.chunk_text or doc["content"]
            model_name = payload.model_name or self._provider.model_name
            model_version = payload.model_version or self._provider.model_version
            vector = (
                payload.embedding
                if payload.embedding is not None
                else await self._provider.embed_text(chunk_text)
            )

            stored = await self._embedding_repo.upsert_embedding(
                conn,
                tenant_id=ctx.tenant_id,
                document_id=document_id,
                chunk_index=payload.chunk_index,
                chunk_text=chunk_text,
                source_locator=payload.source_locator,
                model_name=model_name,
                model_version=model_version,
                embedding=vector,
                classification_level=doc["classification_level"],
                acl_tags=doc["acl_tags"],
            )
            await self._audit_repo.insert_log(
                conn,
                tenant_id=ctx.tenant_id,
                actor_type=ctx.actor_type.value,
                actor_id=ctx.actor_id,
                action="document.embedding_upsert",
                resource_type="document_embedding",
                resource_id=str(stored["id"]),
                decision="allow",
                correlation_id=ctx.correlation_id,
                context_json={
                    "document_id": str(document_id),
                    "chunk_index": payload.chunk_index,
                    "model_name": model_name,
                    "model_version": model_version,
                },
            )
            return stored

    async def list_document_embeddings(
        self,
        ctx: RequestContext,
        document_id: UUID,
        *,
        model_name: str | None = None,
    ) -> list[dict[str, Any]]:
        async with self._db.connection(tenant_id=ctx.tenant_id) as conn:
            doc = await self._document_repo.get_by_id(
                conn,
                tenant_id=ctx.tenant_id,
                document_id=document_id,
            )
            if doc is None:
                raise NotFoundError("Document not found for active tenant")
            return await self._embedding_repo.list_by_document(
                conn,
                tenant_id=ctx.tenant_id,
                document_id=document_id,
                model_name=model_name,
            )
