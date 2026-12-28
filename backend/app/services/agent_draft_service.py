from decimal import Decimal
from typing import Any
from uuid import UUID

from app.core.errors import ConflictError, NotFoundError
from app.core.security import RequestContext, require_approval_access
from app.repositories.agent_draft_repository import AgentDraftRepository
from app.repositories.audit_repository import AuditRepository
from app.repositories.case_repository import CaseRepository
from app.repositories.entity_repository import EntityRepository
from app.repositories.relationship_repository import RelationshipRepository
from app.schemas.agents import DraftApproveRequest, DraftRejectRequest


class AgentDraftService:
    def __init__(
        self,
        db: Any,
        draft_repo: AgentDraftRepository | None = None,
        entity_repo: EntityRepository | None = None,
        relationship_repo: RelationshipRepository | None = None,
        case_repo: CaseRepository | None = None,
        audit_repo: AuditRepository | None = None,
    ) -> None:
        self._db = db
        self._draft_repo = draft_repo or AgentDraftRepository()
        self._entity_repo = entity_repo or EntityRepository()
        self._relationship_repo = relationship_repo or RelationshipRepository()
        self._case_repo = case_repo or CaseRepository()
        self._audit_repo = audit_repo or AuditRepository()

    async def list_drafts(
        self,
        ctx: RequestContext,
        *,
        status: str | None = None,
        draft_type: str | None = None,
        case_id: UUID | None = None,
        entity_id: UUID | None = None,
        limit: int = 50,
        offset: int = 0,
    ) -> tuple[list[dict[str, Any]], int]:
        async with self._db.connection(tenant_id=ctx.tenant_id) as conn:
            return await self._draft_repo.list_drafts(
                conn,
                tenant_id=ctx.tenant_id,
                status=status,
                draft_type=draft_type,
                case_id=case_id,
                entity_id=entity_id,
                limit=limit,
                offset=offset,
            )

    async def get_draft(self, ctx: RequestContext, draft_id: UUID) -> dict[str, Any]:
        async with self._db.connection(tenant_id=ctx.tenant_id) as conn:
            draft = await self._draft_repo.get_by_id(
                conn,
                tenant_id=ctx.tenant_id,
                draft_id=draft_id,
            )
        if draft is None:
            raise NotFoundError("Agent draft not found")
        return draft

    async def approve_draft(
        self,
        ctx: RequestContext,
        draft_id: UUID,
        payload: DraftApproveRequest,
    ) -> dict[str, Any]:
        require_approval_access(ctx)
        async with self._db.transaction(tenant_id=ctx.tenant_id) as conn:
            existing = await self._draft_repo.get_by_id(
                conn,
                tenant_id=ctx.tenant_id,
                draft_id=draft_id,
            )
            if existing is None:
                raise NotFoundError("Agent draft not found")
            if existing["status"] != "pending_approval":
                raise ConflictError("Agent draft has already been resolved")

            applied_action: str | None = None
            if payload.apply_changes:
                applied_action = await self._apply_draft_change(conn, ctx, existing)

            patch: dict[str, Any] = {"applied_action": applied_action}
            if payload.review_note:
                patch["review_note"] = payload.review_note

            updated = await self._draft_repo.update_resolution(
                conn,
                tenant_id=ctx.tenant_id,
                draft_id=draft_id,
                new_status="approved",
                reviewed_by=ctx.actor_id,
                payload_patch=patch,
            )
            if updated is None:
                raise ConflictError("Agent draft has already been resolved")

            await self._audit_repo.insert_log(
                conn,
                tenant_id=ctx.tenant_id,
                actor_type=ctx.actor_type.value,
                actor_id=ctx.actor_id,
                action="agent_draft.approve",
                resource_type="agent_draft",
                resource_id=str(draft_id),
                decision="allow",
                correlation_id=ctx.correlation_id,
                context_json={
                    "draft_type": updated["draft_type"],
                    "applied_action": applied_action,
                    "review_note": payload.review_note,
                },
            )
            return updated

    async def reject_draft(
        self,
        ctx: RequestContext,
        draft_id: UUID,
        payload: DraftRejectRequest,
    ) -> dict[str, Any]:
        require_approval_access(ctx)
        async with self._db.transaction(tenant_id=ctx.tenant_id) as conn:
            existing = await self._draft_repo.get_by_id(
                conn,
                tenant_id=ctx.tenant_id,
                draft_id=draft_id,
            )
            if existing is None:
                raise NotFoundError("Agent draft not found")
            if existing["status"] != "pending_approval":
                raise ConflictError("Agent draft has already been resolved")

            updated = await self._draft_repo.update_resolution(
                conn,
                tenant_id=ctx.tenant_id,
                draft_id=draft_id,
                new_status="rejected",
                reviewed_by=ctx.actor_id,
                payload_patch={"rejection_reason": payload.reason},
            )
            if updated is None:
                raise ConflictError("Agent draft has already been resolved")

            await self._audit_repo.insert_log(
                conn,
                tenant_id=ctx.tenant_id,
                actor_type=ctx.actor_type.value,
                actor_id=ctx.actor_id,
                action="agent_draft.reject",
                resource_type="agent_draft",
                resource_id=str(draft_id),
                decision="allow",
                correlation_id=ctx.correlation_id,
                context_json={"draft_type": updated["draft_type"], "reason": payload.reason},
            )
            return updated

    async def _apply_draft_change(
        self,
        conn: Any,
        ctx: RequestContext,
        draft: dict[str, Any],
    ) -> str | None:
        draft_type = draft["draft_type"]
        data = draft["payload"]

        if draft_type == "risk_summary":
            entity_id_raw = data.get("entity_id")
            recommended_risk = data.get("recommended_risk_level")
            if entity_id_raw is not None and recommended_risk is not None:
                updated_entity = await self._entity_repo.update(
                    conn,
                    tenant_id=ctx.tenant_id,
                    entity_id=UUID(str(entity_id_raw)),
                    updates={"risk_level": int(recommended_risk)},
                )
                if updated_entity is not None:
                    return f"entity.risk_level={int(recommended_risk)}"
            return None

        if draft_type == "case_note" and draft.get("case_id") is not None:
            case = await self._case_repo.get_by_id(
                conn,
                tenant_id=ctx.tenant_id,
                case_id=draft["case_id"],
            )
            if case is not None:
                note = str(data.get("summary", "")).strip()
                if note:
                    existing_desc = str(case.get("description") or "").strip()
                    merged_desc = f"{existing_desc}\n\n[KYC Note] {note}" if existing_desc else f"[KYC Note] {note}"
                    await self._case_repo.update(
                        conn,
                        tenant_id=ctx.tenant_id,
                        case_id=draft["case_id"],
                        updates={"description": merged_desc},
                    )
                    return "case.description_appended"
            return None

        if draft_type == "relationship":
            src = data.get("source_entity_id")
            dst = data.get("target_entity_id")
            rel_type = data.get("relation_type")
            if src and dst and rel_type and str(src) != str(dst):
                src_id = UUID(str(src))
                dst_id = UUID(str(dst))
                ok = await self._relationship_repo.entities_exist_for_tenant(
                    conn,
                    tenant_id=ctx.tenant_id,
                    source_entity_id=src_id,
                    target_entity_id=dst_id,
                )
                if ok:
                    await self._relationship_repo.create(
                        conn,
                        tenant_id=ctx.tenant_id,
                        source_entity_id=src_id,
                        target_entity_id=dst_id,
                        relation_type=str(rel_type),
                        weight=Decimal(str(data.get("weight", "0.800"))),
                        confidence=Decimal(str(data.get("confidence", "0.800"))),
                        risk_level=int(data.get("risk_level", 2)),
                        valid_from=None,
                        valid_to=None,
                        evidence_document_id=None,
                        attributes={"source": "approved_agent_draft", "draft_id": str(draft["id"])},
                        classification_level=2,
                        acl_tags=[],
                    )
                    return f"relationship.created:{rel_type}"
            return None

        return None
