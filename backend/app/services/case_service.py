from typing import Any
from uuid import UUID

from app.core.errors import ConflictError, NotFoundError
from app.core.security import RequestContext, require_write_access
from app.repositories.audit_repository import AuditRepository
from app.repositories.case_repository import CaseRepository
from app.repositories.entity_repository import EntityRepository
from app.schemas.cases import CaseCreate, CaseEntityLinkRequest, CaseUpdate


class CaseService:
    def __init__(
        self,
        db: Any,
        case_repo: CaseRepository | None = None,
        entity_repo: EntityRepository | None = None,
        audit_repo: AuditRepository | None = None,
    ) -> None:
        self._db = db
        self._case_repo = case_repo or CaseRepository()
        self._entity_repo = entity_repo or EntityRepository()
        self._audit_repo = audit_repo or AuditRepository()

    async def create_case(self, ctx: RequestContext, payload: CaseCreate) -> dict[str, Any]:
        require_write_access(ctx)
        try:
            async with self._db.transaction(tenant_id=ctx.tenant_id) as conn:
                created = await self._case_repo.create(
                    conn,
                    tenant_id=ctx.tenant_id,
                    case_code=payload.case_code,
                    title=payload.title,
                    description=payload.description,
                    priority=payload.priority,
                    classification_level=payload.classification_level,
                    acl_tags=payload.acl_tags,
                    created_by=ctx.actor_id,
                )
                await self._audit_repo.insert_log(
                    conn,
                    tenant_id=ctx.tenant_id,
                    actor_type=ctx.actor_type.value,
                    actor_id=ctx.actor_id,
                    action="case.create",
                    resource_type="case",
                    resource_id=str(created["id"]),
                    decision="allow",
                    correlation_id=ctx.correlation_id,
                    context_json={"case_code": created["case_code"]},
                )
                return created
        except Exception as exc:
            if getattr(exc, "sqlstate", None) == "23505":
                raise ConflictError("Case code already exists for this tenant") from exc
            raise

    async def get_case(self, ctx: RequestContext, case_id: UUID) -> dict[str, Any]:
        async with self._db.connection(tenant_id=ctx.tenant_id) as conn:
            case = await self._case_repo.get_by_id(conn, tenant_id=ctx.tenant_id, case_id=case_id)
        if case is None:
            raise NotFoundError("Case not found")
        return case

    async def list_cases(
        self,
        ctx: RequestContext,
        *,
        status: str | None = None,
        priority: int | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[dict[str, Any]], int]:
        async with self._db.connection(tenant_id=ctx.tenant_id) as conn:
            return await self._case_repo.list_cases(
                conn,
                tenant_id=ctx.tenant_id,
                status=status,
                priority=priority,
                limit=limit,
                offset=offset,
            )

    async def update_case(
        self,
        ctx: RequestContext,
        case_id: UUID,
        payload: CaseUpdate,
    ) -> dict[str, Any]:
        require_write_access(ctx)
        raw_updates = payload.model_dump(exclude_unset=True)
        if "status" in raw_updates and raw_updates["status"] is not None:
            raw_updates["status"] = raw_updates["status"].value
        async with self._db.transaction(tenant_id=ctx.tenant_id) as conn:
            updated = await self._case_repo.update(
                conn,
                tenant_id=ctx.tenant_id,
                case_id=case_id,
                updates=raw_updates,
            )
            if updated is None:
                raise NotFoundError("Case not found")
            await self._audit_repo.insert_log(
                conn,
                tenant_id=ctx.tenant_id,
                actor_type=ctx.actor_type.value,
                actor_id=ctx.actor_id,
                action="case.update",
                resource_type="case",
                resource_id=str(case_id),
                decision="allow",
                correlation_id=ctx.correlation_id,
                context_json={"updated_fields": sorted(raw_updates.keys())},
            )
            return updated

    async def link_entity(
        self,
        ctx: RequestContext,
        case_id: UUID,
        payload: CaseEntityLinkRequest,
    ) -> dict[str, Any]:
        require_write_access(ctx)
        async with self._db.transaction(tenant_id=ctx.tenant_id) as conn:
            case = await self._case_repo.get_by_id(conn, tenant_id=ctx.tenant_id, case_id=case_id)
            if case is None:
                raise NotFoundError("Case not found")
            entity = await self._entity_repo.get_by_id(
                conn,
                tenant_id=ctx.tenant_id,
                entity_id=payload.entity_id,
            )
            if entity is None:
                raise NotFoundError("Entity not found for active tenant")
            linked = await self._case_repo.link_entity(
                conn,
                tenant_id=ctx.tenant_id,
                case_id=case_id,
                entity_id=payload.entity_id,
                role_in_case=payload.role_in_case,
            )
            await self._audit_repo.insert_log(
                conn,
                tenant_id=ctx.tenant_id,
                actor_type=ctx.actor_type.value,
                actor_id=ctx.actor_id,
                action="case.link_entity",
                resource_type="case",
                resource_id=str(case_id),
                decision="allow",
                correlation_id=ctx.correlation_id,
                context_json={"entity_id": str(payload.entity_id), "role_in_case": payload.role_in_case},
            )
            return linked

    async def unlink_entity(
        self,
        ctx: RequestContext,
        case_id: UUID,
        entity_id: UUID,
    ) -> dict[str, Any]:
        require_write_access(ctx)
        async with self._db.transaction(tenant_id=ctx.tenant_id) as conn:
            removed = await self._case_repo.unlink_entity(
                conn,
                tenant_id=ctx.tenant_id,
                case_id=case_id,
                entity_id=entity_id,
            )
            if not removed:
                raise NotFoundError("Case entity link not found")
            await self._audit_repo.insert_log(
                conn,
                tenant_id=ctx.tenant_id,
                actor_type=ctx.actor_type.value,
                actor_id=ctx.actor_id,
                action="case.unlink_entity",
                resource_type="case",
                resource_id=str(case_id),
                decision="allow",
                correlation_id=ctx.correlation_id,
                context_json={"entity_id": str(entity_id)},
            )
            return {"case_id": str(case_id), "entity_id": str(entity_id), "unlinked": True}
