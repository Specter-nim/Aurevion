from typing import Any

from app.core.security import RequestContext
from app.repositories.audit_repository import AuditRepository


class AuditService:
    def __init__(
        self,
        db: Any,
        audit_repo: AuditRepository | None = None,
    ) -> None:
        self._db = db
        self._audit_repo = audit_repo or AuditRepository()

    async def list_audit_logs(
        self,
        ctx: RequestContext,
        *,
        resource_id: str | None = None,
        actor_id: str | None = None,
        action: str | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[dict[str, Any]], int]:
        async with self._db.connection(tenant_id=ctx.tenant_id) as conn:
            return await self._audit_repo.list_logs(
                conn,
                tenant_id=ctx.tenant_id,
                resource_id=resource_id,
                actor_id=actor_id,
                action=action,
                limit=limit,
                offset=offset,
            )
