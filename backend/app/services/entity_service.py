from typing import Any
from uuid import UUID

from app.core.errors import ConflictError, NotFoundError
from app.core.security import RequestContext, require_write_access
from app.repositories.audit_repository import AuditRepository
from app.repositories.entity_repository import EntityRepository
from app.schemas.entities import EntityCreate, EntityUpdate


def _is_unique_violation(exc: Exception) -> bool:
    return getattr(exc, "sqlstate", None) == "23505"


def _is_fk_violation(exc: Exception) -> bool:
    return getattr(exc, "sqlstate", None) == "23503"


class EntityService:
    def __init__(
        self,
        db: Any,
        entity_repo: EntityRepository | None = None,
        audit_repo: AuditRepository | None = None,
    ) -> None:
        self._db = db
        self._entity_repo = entity_repo or EntityRepository()
        self._audit_repo = audit_repo or AuditRepository()

    async def create_entity(self, ctx: RequestContext, payload: EntityCreate) -> dict[str, Any]:
        require_write_access(ctx)
        try:
            async with self._db.transaction(tenant_id=ctx.tenant_id) as conn:
                created = await self._entity_repo.create(
                    conn,
                    tenant_id=ctx.tenant_id,
                    entity_type=payload.entity_type.value,
                    canonical_name=payload.canonical_name,
                    risk_level=payload.risk_level,
                    classification_level=payload.classification_level,
                    acl_tags=payload.acl_tags,
                    attributes=payload.attributes,
                )
                await self._audit_repo.insert_log(
                    conn,
                    tenant_id=ctx.tenant_id,
                    actor_type=ctx.actor_type.value,
                    actor_id=ctx.actor_id,
                    action="entity.create",
                    resource_type="entity",
                    resource_id=str(created["id"]),
                    decision="allow",
                    correlation_id=ctx.correlation_id,
                    context_json={"entity_type": created["entity_type"], "risk_level": created["risk_level"]},
                )
                return created
        except Exception as exc:
            if _is_unique_violation(exc):
                raise ConflictError("Entity conflict with existing record") from exc
            if _is_fk_violation(exc):
                raise NotFoundError("Referenced tenant does not exist") from exc
            raise

    async def get_entity(self, ctx: RequestContext, entity_id: UUID) -> dict[str, Any]:
        async with self._db.connection(tenant_id=ctx.tenant_id) as conn:
            entity = await self._entity_repo.get_by_id(conn, tenant_id=ctx.tenant_id, entity_id=entity_id)
        if entity is None:
            raise NotFoundError("Entity not found")
        return entity

    async def list_entities(
        self,
        ctx: RequestContext,
        *,
        entity_type: str | None = None,
        risk_level: int | None = None,
        status: str | None = None,
        attributes_filter: dict[str, Any] | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[dict[str, Any]], int]:
        async with self._db.connection(tenant_id=ctx.tenant_id) as conn:
            return await self._entity_repo.list_entities(
                conn,
                tenant_id=ctx.tenant_id,
                entity_type=entity_type,
                risk_level=risk_level,
                status=status,
                attributes_filter=attributes_filter,
                limit=limit,
                offset=offset,
            )

    async def update_entity(
        self,
        ctx: RequestContext,
        entity_id: UUID,
        payload: EntityUpdate,
    ) -> dict[str, Any]:
        require_write_access(ctx)
        updates = payload.model_dump(exclude_unset=True)
        async with self._db.transaction(tenant_id=ctx.tenant_id) as conn:
            updated = await self._entity_repo.update(
                conn,
                tenant_id=ctx.tenant_id,
                entity_id=entity_id,
                updates=updates,
            )
            if updated is None:
                raise NotFoundError("Entity not found")
            await self._audit_repo.insert_log(
                conn,
                tenant_id=ctx.tenant_id,
                actor_type=ctx.actor_type.value,
                actor_id=ctx.actor_id,
                action="entity.update",
                resource_type="entity",
                resource_id=str(entity_id),
                decision="allow",
                correlation_id=ctx.correlation_id,
                context_json={"updated_fields": sorted(updates.keys()), "version": updated["version"]},
            )
            return updated

    async def delete_entity(self, ctx: RequestContext, entity_id: UUID) -> dict[str, Any]:
        require_write_access(ctx)
        async with self._db.transaction(tenant_id=ctx.tenant_id) as conn:
            deleted = await self._entity_repo.soft_delete(
                conn,
                tenant_id=ctx.tenant_id,
                entity_id=entity_id,
            )
            if deleted is None:
                raise NotFoundError("Entity not found")
            await self._audit_repo.insert_log(
                conn,
                tenant_id=ctx.tenant_id,
                actor_type=ctx.actor_type.value,
                actor_id=ctx.actor_id,
                action="entity.soft_delete",
                resource_type="entity",
                resource_id=str(entity_id),
                decision="allow",
                correlation_id=ctx.correlation_id,
                context_json={"status": deleted["status"]},
            )
            return deleted
