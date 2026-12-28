from typing import Any
from uuid import UUID

from app.core.errors import ConflictError, NotFoundError
from app.core.security import RequestContext, require_write_access
from app.repositories.audit_repository import AuditRepository
from app.repositories.document_repository import DocumentRepository
from app.schemas.documents import DocumentCreate


class DocumentService:
    def __init__(
        self,
        db: Any,
        doc_repo: DocumentRepository | None = None,
        audit_repo: AuditRepository | None = None,
    ) -> None:
        self._db = db
        self._doc_repo = doc_repo or DocumentRepository()
        self._audit_repo = audit_repo or AuditRepository()

    async def ingest_document(self, ctx: RequestContext, payload: DocumentCreate) -> dict[str, Any]:
        require_write_access(ctx)
        try:
            async with self._db.transaction(tenant_id=ctx.tenant_id) as conn:
                created = await self._doc_repo.create(
                    conn,
                    tenant_id=ctx.tenant_id,
                    title=payload.title,
                    source_uri=payload.source_uri,
                    sha256_hash=payload.sha256_hash,
                    language=payload.language.value,
                    content=payload.content,
                    metadata=payload.metadata,
                    classification_level=payload.classification_level,
                    acl_tags=payload.acl_tags,
                )
                await self._audit_repo.insert_log(
                    conn,
                    tenant_id=ctx.tenant_id,
                    actor_type=ctx.actor_type.value,
                    actor_id=ctx.actor_id,
                    action="document.ingest",
                    resource_type="document",
                    resource_id=str(created["id"]),
                    decision="allow",
                    correlation_id=ctx.correlation_id,
                    context_json={"language": created["language"], "sha256_hash": created["sha256_hash"]},
                )
                return created
        except Exception as exc:
            if getattr(exc, "sqlstate", None) == "23505":
                raise ConflictError("Document with identical SHA-256 hash already exists for this tenant") from exc
            raise

    async def get_document(self, ctx: RequestContext, document_id: UUID) -> dict[str, Any]:
        async with self._db.connection(tenant_id=ctx.tenant_id) as conn:
            doc = await self._doc_repo.get_by_id(
                conn,
                tenant_id=ctx.tenant_id,
                document_id=document_id,
            )
        if doc is None:
            raise NotFoundError("Document not found")
        return doc

    async def list_documents(
        self,
        ctx: RequestContext,
        *,
        language: str | None = None,
        classification_level: int | None = None,
        search_query: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[dict[str, Any]], int]:
        async with self._db.connection(tenant_id=ctx.tenant_id) as conn:
            return await self._doc_repo.list_documents(
                conn,
                tenant_id=ctx.tenant_id,
                language=language,
                classification_level=classification_level,
                search_query=search_query,
                limit=limit,
                offset=offset,
            )
