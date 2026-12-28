from typing import Any
from uuid import UUID

from app.core.errors import BadRequestError, NotFoundError
from app.core.security import RequestContext, require_write_access
from app.repositories.audit_repository import AuditRepository
from app.repositories.relationship_repository import RelationshipRepository
from app.schemas.relationships import RelationshipCreate


class RelationshipService:
    def __init__(
        self,
        db: Any,
        rel_repo: RelationshipRepository | None = None,
        audit_repo: AuditRepository | None = None,
    ) -> None:
        self._db = db
        self._rel_repo = rel_repo or RelationshipRepository()
        self._audit_repo = audit_repo or AuditRepository()

    async def create_relationship(
        self,
        ctx: RequestContext,
        payload: RelationshipCreate,
    ) -> dict[str, Any]:
        require_write_access(ctx)
        if payload.source_entity_id == payload.target_entity_id:
            raise BadRequestError("Self-loop relationships are not allowed")
        async with self._db.transaction(tenant_id=ctx.tenant_id) as conn:
            valid_entities = await self._rel_repo.entities_exist_for_tenant(
                conn,
                tenant_id=ctx.tenant_id,
                source_entity_id=payload.source_entity_id,
                target_entity_id=payload.target_entity_id,
            )
            if not valid_entities:
                raise NotFoundError("Source and target entities must belong to the active tenant")
            created = await self._rel_repo.create(
                conn,
                tenant_id=ctx.tenant_id,
                source_entity_id=payload.source_entity_id,
                target_entity_id=payload.target_entity_id,
                relation_type=payload.relation_type,
                weight=payload.weight,
                confidence=payload.confidence,
                risk_level=payload.risk_level,
                valid_from=payload.valid_from,
                valid_to=payload.valid_to,
                evidence_document_id=payload.evidence_document_id,
                attributes=payload.attributes,
                classification_level=payload.classification_level,
                acl_tags=payload.acl_tags,
            )
            await self._audit_repo.insert_log(
                conn,
                tenant_id=ctx.tenant_id,
                actor_type=ctx.actor_type.value,
                actor_id=ctx.actor_id,
                action="relationship.create",
                resource_type="relationship",
                resource_id=str(created["id"]),
                decision="allow",
                correlation_id=ctx.correlation_id,
                context_json={
                    "source_entity_id": str(payload.source_entity_id),
                    "target_entity_id": str(payload.target_entity_id),
                    "relation_type": payload.relation_type,
                },
            )
            return created

    async def list_relationships(
        self,
        ctx: RequestContext,
        *,
        source_entity_id: UUID | None = None,
        target_entity_id: UUID | None = None,
        relation_type: str | None = None,
        risk_level: int | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[dict[str, Any]], int]:
        async with self._db.connection(tenant_id=ctx.tenant_id) as conn:
            return await self._rel_repo.list_relationships(
                conn,
                tenant_id=ctx.tenant_id,
                source_entity_id=source_entity_id,
                target_entity_id=target_entity_id,
                relation_type=relation_type,
                risk_level=risk_level,
                limit=limit,
                offset=offset,
            )

    async def delete_relationship(
        self,
        ctx: RequestContext,
        relationship_id: UUID,
    ) -> dict[str, Any]:
        require_write_access(ctx)
        async with self._db.transaction(tenant_id=ctx.tenant_id) as conn:
            deleted = await self._rel_repo.soft_delete(
                conn,
                tenant_id=ctx.tenant_id,
                relationship_id=relationship_id,
            )
            if deleted is None:
                raise NotFoundError("Relationship not found")
            await self._audit_repo.insert_log(
                conn,
                tenant_id=ctx.tenant_id,
                actor_type=ctx.actor_type.value,
                actor_id=ctx.actor_id,
                action="relationship.revoke",
                resource_type="relationship",
                resource_id=str(relationship_id),
                decision="allow",
                correlation_id=ctx.correlation_id,
                context_json={"relation_type": deleted["relation_type"]},
            )
            return deleted
