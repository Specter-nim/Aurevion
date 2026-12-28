from contextlib import asynccontextmanager
import json
from typing import Any, AsyncIterator

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.agents.kyc_agent import KycAgentOrchestrator
from app.api.health import router as health_router
from app.api.v1.router import api_v1_router
from app.core.auth import InMemoryRateLimiter
from app.core.config import Settings, get_settings
from app.core.database import db_manager
from app.core.errors import register_exception_handlers
from app.providers.embeddings import (
    DeterministicHashEmbeddingProvider,
    EmbeddingProvider,
    OllamaEmbeddingProvider,
)
from app.providers.llm import DeterministicKYCLLMProvider, LLMProvider, OllamaLLMProvider
from app.repositories.agent_draft_repository import AgentDraftRepository
from app.repositories.audit_repository import AuditRepository
from app.repositories.auth_repository import AuthRepository
from app.repositories.case_repository import CaseRepository
from app.repositories.document_repository import DocumentRepository
from app.repositories.embedding_repository import EmbeddingRepository
from app.repositories.entity_repository import EntityRepository
from app.repositories.graph_repository import GraphRepository
from app.repositories.relationship_repository import RelationshipRepository
from app.repositories.search_repository import SearchRepository
from app.services.agent_draft_service import AgentDraftService
from app.services.agent_service import AgentService
from app.services.audit_service import AuditService
from app.services.auth_service import AuthService
from app.services.case_service import CaseService
from app.services.document_service import DocumentService
from app.services.embedding_service import EmbeddingService
from app.services.entity_service import EntityService
from app.services.graph_service import GraphService
from app.services.relationship_service import RelationshipService
from app.services.search_service import SearchService


def _resolve_embedding_provider(
    settings: Settings,
    explicit: EmbeddingProvider | None,
) -> EmbeddingProvider:
    if explicit is not None:
        return explicit
    if settings.embedding_provider == "ollama":
        return OllamaEmbeddingProvider(
            base_url=settings.ollama_base_url,
            model_name=settings.ollama_embed_model,
            dimensions=settings.embedding_dimensions,
            timeout_seconds=settings.ollama_timeout_seconds,
            keep_alive=settings.ollama_keep_alive,
        )
    return DeterministicHashEmbeddingProvider(
        model_name=settings.embedding_model,
        dimensions=settings.embedding_dimensions,
    )


def _resolve_llm_provider(settings: Settings, explicit: LLMProvider | None) -> LLMProvider:
    if explicit is not None:
        return explicit
    if settings.llm_provider == "ollama":
        return OllamaLLMProvider(
            base_url=settings.ollama_base_url,
            model_name=settings.ollama_model,
            timeout_seconds=settings.ollama_timeout_seconds,
            keep_alive=settings.ollama_keep_alive,
        )
    return DeterministicKYCLLMProvider()


def _exceeds_json_depth(value: Any, max_depth: int, current_depth: int = 0) -> bool:
    if current_depth > max_depth:
        return True
    if isinstance(value, dict):
        return any(_exceeds_json_depth(v, max_depth, current_depth + 1) for v in value.values())
    if isinstance(value, list):
        return any(_exceeds_json_depth(v, max_depth, current_depth + 1) for v in value)
    return False


def create_app(
    settings: Settings | None = None,
    database: Any | None = None,
    *,
    entity_repo: Any | None = None,
    relationship_repo: Any | None = None,
    case_repo: Any | None = None,
    document_repo: Any | None = None,
    audit_repo: Any | None = None,
    graph_repo: Any | None = None,
    embedding_repo: Any | None = None,
    search_repo: Any | None = None,
    agent_draft_repo: Any | None = None,
    auth_repo: Any | None = None,
    embedding_provider: EmbeddingProvider | None = None,
    llm_provider: LLMProvider | None = None,
    rate_limiter: InMemoryRateLimiter | None = None,
) -> FastAPI:
    app_settings = settings or get_settings()
    app_db = database or db_manager
    resolved_audit_repo = audit_repo or AuditRepository()
    resolved_entity_repo = entity_repo or EntityRepository()
    resolved_rel_repo = relationship_repo or RelationshipRepository()
    resolved_case_repo = case_repo or CaseRepository()
    resolved_doc_repo = document_repo or DocumentRepository()
    resolved_graph_repo = graph_repo or GraphRepository()
    resolved_embedding_repo = embedding_repo or EmbeddingRepository()
    resolved_search_repo = search_repo or SearchRepository()
    resolved_draft_repo = agent_draft_repo or AgentDraftRepository()
    resolved_auth_repo = auth_repo or AuthRepository()
    resolved_provider = _resolve_embedding_provider(app_settings, embedding_provider)
    resolved_llm = _resolve_llm_provider(app_settings, llm_provider)

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        if hasattr(app_db, "connect"):
            await app_db.connect()
        yield
        if hasattr(app_db, "dispose"):
            await app_db.dispose()

    app = FastAPI(
        title=app_settings.app_name,
        version="0.5.0",
        lifespan=lifespan,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=app_settings.cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=[
            "Authorization",
            "X-Tenant-Id",
            "X-Actor-Id",
            "X-Actor-Role",
            "X-Correlation-Id",
            "Content-Type",
        ],
    )

    @app.middleware("http")
    async def security_hardening_middleware(request: Request, call_next: Any) -> Any:
        if request.method in ("POST", "PUT", "PATCH"):
            body = await request.body()
            if len(body) > app_settings.max_request_body_bytes:
                return JSONResponse(
                    status_code=413,
                    content={"detail": "Request payload too large", "code": "payload_too_large"},
                )
            content_type = (request.headers.get("content-type") or "").lower()
            if body and "application/json" in content_type:
                try:
                    parsed = json.loads(body)
                except ValueError:
                    return JSONResponse(
                        status_code=400,
                        content={"detail": "Malformed JSON body", "code": "bad_request"},
                    )
                if _exceeds_json_depth(parsed, app_settings.max_json_depth):
                    return JSONResponse(
                        status_code=400,
                        content={"detail": "JSON nesting depth limit exceeded", "code": "bad_request"},
                    )

        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "no-referrer"
        if request.url.path.startswith("/api/v1/auth"):
            response.headers["Cache-Control"] = "no-store"
        return response

    register_exception_handlers(app)

    entity_service = EntityService(app_db, resolved_entity_repo, resolved_audit_repo)
    relationship_service = RelationshipService(app_db, resolved_rel_repo, resolved_audit_repo)
    case_service = CaseService(
        app_db,
        resolved_case_repo,
        resolved_entity_repo,
        resolved_audit_repo,
    )
    document_service = DocumentService(app_db, resolved_doc_repo, resolved_audit_repo)
    embedding_service = EmbeddingService(
        app_db,
        resolved_embedding_repo,
        resolved_doc_repo,
        resolved_audit_repo,
        resolved_provider,
    )
    graph_service = GraphService(app_db, resolved_graph_repo)
    search_service = SearchService(app_db, resolved_search_repo, resolved_provider)
    orchestrator = KycAgentOrchestrator(
        entity_service=entity_service,
        graph_service=graph_service,
        search_service=search_service,
        case_service=case_service,
        llm_provider=resolved_llm,
        max_steps=app_settings.agent_max_steps,
    )
    agent_service = AgentService(
        app_db,
        orchestrator,
        resolved_draft_repo,
        resolved_audit_repo,
    )
    agent_draft_service = AgentDraftService(
        app_db,
        resolved_draft_repo,
        resolved_entity_repo,
        resolved_rel_repo,
        resolved_case_repo,
        resolved_audit_repo,
    )
    auth_service = AuthService(
        app_db,
        app_settings,
        resolved_auth_repo,
        resolved_audit_repo,
        rate_limiter,
    )

    app.state.settings = app_settings
    app.state.db = app_db
    app.state.auth_service = auth_service
    app.state.entity_service = entity_service
    app.state.relationship_service = relationship_service
    app.state.case_service = case_service
    app.state.document_service = document_service
    app.state.embedding_service = embedding_service
    app.state.graph_service = graph_service
    app.state.search_service = search_service
    app.state.agent_service = agent_service
    app.state.agent_draft_service = agent_draft_service
    app.state.audit_service = AuditService(app_db, resolved_audit_repo)

    app.include_router(health_router)
    app.include_router(api_v1_router)
    return app


app = create_app()
