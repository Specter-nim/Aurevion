from typing import Any
from uuid import UUID

from app.agents.guardrails import (
    StepBudget,
    enforce_privacy_policy,
    sanitize_untrusted_text,
)
from app.core.errors import NotFoundError
from app.core.security import RequestContext
from app.providers.llm import DeterministicKYCLLMProvider, LLMProvider
from app.schemas.agents import KycInvestigateRequest
from app.schemas.graph import GraphTraverseRequest, TraversalDirection
from app.schemas.search import HybridSearchRequest, SearchLanguage
from app.services.case_service import CaseService
from app.services.entity_service import EntityService
from app.services.graph_service import GraphService
from app.services.search_service import SearchService


class KycAgentOrchestrator:
    def __init__(
        self,
        *,
        entity_service: EntityService,
        graph_service: GraphService,
        search_service: SearchService,
        case_service: CaseService,
        llm_provider: LLMProvider | None = None,
        max_steps: int = 5,
    ) -> None:
        self._entity_service = entity_service
        self._graph_service = graph_service
        self._search_service = search_service
        self._case_service = case_service
        self._llm_provider = llm_provider or DeterministicKYCLLMProvider()
        self._max_steps = max_steps

    @property
    def llm_provider(self) -> LLMProvider:
        return self._llm_provider

    async def run_investigation(
        self,
        ctx: RequestContext,
        payload: KycInvestigateRequest,
    ) -> dict[str, Any]:
        budget = StepBudget(max_steps=self._max_steps)

        entity = await self._entity_service.get_entity(ctx, payload.entity_id)
        budget.record_tool_call(
            "get_entity",
            {"entity_id": str(payload.entity_id), "risk_level": entity["risk_level"]},
        )

        graph = await self._graph_service.traverse(
            ctx,
            GraphTraverseRequest(
                root_entity_id=payload.entity_id,
                max_depth=payload.max_depth,
                max_nodes=100,
                direction=TraversalDirection.BOTH,
            ),
        )
        budget.record_tool_call(
            "traverse_graph",
            {
                "nodes": len(graph["nodes"]),
                "edges": len(graph["edges"]),
                "cycles_detected": graph["cycles_detected"],
            },
        )

        search_query = payload.query or str(entity["canonical_name"])
        search_result = await self._search_service.search_hybrid(
            ctx,
            HybridSearchRequest(
                query=search_query,
                lang=SearchLanguage.BOTH,
                ef_search=80,
                limit=10,
            ),
        )
        raw_docs = search_result["items"]
        budget.record_tool_call(
            "hybrid_search",
            {"query": search_query, "hits": len(raw_docs)},
        )

        case_context: dict[str, Any] | None = None
        if payload.case_id is not None:
            case_context = await self._case_service.get_case(ctx, payload.case_id)
            if case_context is None:
                raise NotFoundError("Case not found for active tenant")
            budget.record_tool_call("get_case_context", {"case_id": str(payload.case_id)})

        enforce_privacy_policy(
            provider_is_local=self._llm_provider.is_local,
            documents=raw_docs,
        )

        injection_warnings: list[str] = []
        sanitized_docs: list[dict[str, Any]] = []
        evidence_ids: list[UUID] = []

        for doc in raw_docs:
            doc_id = doc["document_id"]
            if isinstance(doc_id, str):
                doc_id = UUID(doc_id)
            if doc_id not in evidence_ids:
                evidence_ids.append(doc_id)
            clean_snippet, warnings = sanitize_untrusted_text(str(doc.get("snippet") or doc.get("title") or ""))
            for w in warnings:
                if w not in injection_warnings:
                    injection_warnings.append(w)
            sanitized_docs.append(
                {
                    "document_id": str(doc_id),
                    "title": str(doc.get("title", "")),
                    "snippet": clean_snippet,
                    "classification_level": int(doc.get("classification_level", 2)),
                }
            )

        if not evidence_ids:
            evidence_ids.append(payload.entity_id)

        llm_context = {
            "entity": {
                "id": str(entity["id"]),
                "entity_type": entity["entity_type"],
                "canonical_name": entity["canonical_name"],
                "risk_level": entity["risk_level"],
            },
            "graph": {
                "nodes": graph["nodes"],
                "edges": graph["edges"],
                "cycles_detected": graph["cycles_detected"],
                "depth_reached": graph["depth_reached"],
            },
            "documents": sanitized_docs,
            "case": {"id": str(case_context["id"]), "case_code": case_context["case_code"]}
            if case_context is not None
            else None,
        }

        synthesis = await self._llm_provider.synthesize_kyc(llm_context)

        draft_payload = {
            "entity_id": str(payload.entity_id),
            "summary": synthesis["summary"],
            "alerts": synthesis["alerts"],
            "recommended_risk_level": synthesis["recommended_risk_level"],
            "cycles_detected": synthesis["cycles_detected"],
            "tool_calls": budget.executed_tools,
            "injection_warnings": injection_warnings,
            "provider": self._llm_provider.provider_name,
            "model_name": self._llm_provider.model_name,
            "is_local": self._llm_provider.is_local,
        }

        return {
            "draft_payload": draft_payload,
            "evidence_ids": evidence_ids,
            "tool_calls": budget.executed_tools,
            "injection_warnings": injection_warnings,
            "provider": self._llm_provider.provider_name,
            "model_name": self._llm_provider.model_name,
            "is_local": self._llm_provider.is_local,
        }
