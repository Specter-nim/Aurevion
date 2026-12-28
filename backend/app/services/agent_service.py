import time
from typing import Any

from app.agents.guardrails import PrivacyPolicyViolationError
from app.agents.kyc_agent import KycAgentOrchestrator
from app.core.errors import ForbiddenError
from app.core.security import RequestContext, require_write_access
from app.repositories.agent_draft_repository import AgentDraftRepository
from app.repositories.audit_repository import AuditRepository
from app.schemas.agents import KycInvestigateRequest


class AgentService:
    def __init__(
        self,
        db: Any,
        orchestrator: KycAgentOrchestrator,
        draft_repo: AgentDraftRepository | None = None,
        audit_repo: AuditRepository | None = None,
    ) -> None:
        self._db = db
        self._orchestrator = orchestrator
        self._draft_repo = draft_repo or AgentDraftRepository()
        self._audit_repo = audit_repo or AuditRepository()

    async def investigate_kyc(
        self,
        ctx: RequestContext,
        payload: KycInvestigateRequest,
    ) -> dict[str, Any]:
        require_write_access(ctx)
        started = time.perf_counter()

        try:
            outcome = await self._orchestrator.run_investigation(ctx, payload)
        except PrivacyPolicyViolationError as exc:
            async with self._db.transaction(tenant_id=ctx.tenant_id) as conn:
                await self._audit_repo.insert_log(
                    conn,
                    tenant_id=ctx.tenant_id,
                    actor_type="ai_agent",
                    actor_id="kyc_agent",
                    delegated_by_user_id=ctx.actor_id,
                    action="agent.privacy_block",
                    resource_type="entity",
                    resource_id=str(payload.entity_id),
                    decision="deny",
                    correlation_id=ctx.correlation_id,
                    context_json={
                        "provider": self._orchestrator.llm_provider.provider_name,
                        "blocked_document_ids": exc.blocked_document_ids,
                    },
                )
            raise ForbiddenError(exc.detail) from exc

        elapsed_ms = round((time.perf_counter() - started) * 1000.0, 3)

        async with self._db.transaction(tenant_id=ctx.tenant_id) as conn:
            draft = await self._draft_repo.create(
                conn,
                tenant_id=ctx.tenant_id,
                case_id=payload.case_id,
                draft_type=payload.draft_type.value,
                payload=outcome["draft_payload"],
                evidence_ids=outcome["evidence_ids"],
                requested_by=ctx.actor_id,
            )
            await self._audit_repo.insert_log(
                conn,
                tenant_id=ctx.tenant_id,
                actor_type="ai_agent",
                actor_id="kyc_agent",
                delegated_by_user_id=ctx.actor_id,
                action="agent.kyc_investigate",
                resource_type="agent_draft",
                resource_id=str(draft["id"]),
                decision="allow",
                correlation_id=ctx.correlation_id,
                context_json={
                    "entity_id": str(payload.entity_id),
                    "tool_calls": outcome["tool_calls"],
                    "evidence_ids": [str(eid) for eid in outcome["evidence_ids"]],
                    "injection_warnings": outcome["injection_warnings"],
                    "provider": outcome["provider"],
                    "model_name": outcome["model_name"],
                    "is_local": outcome["is_local"],
                    "elapsed_ms": elapsed_ms,
                },
            )

        return {
            "draft": draft,
            "tool_calls": outcome["tool_calls"],
            "injection_warnings": outcome["injection_warnings"],
            "provider": outcome["provider"],
            "model_name": outcome["model_name"],
            "elapsed_ms": elapsed_ms,
        }
