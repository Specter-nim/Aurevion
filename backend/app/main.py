from contextlib import asynccontextmanager
from typing import Any, AsyncIterator

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.health import router as health_router
from app.api.v1.router import api_v1_router
from app.core.config import Settings, get_settings
from app.core.database import DatabaseManager, db_manager
from app.core.errors import register_exception_handlers
from app.repositories.audit_repository import AuditRepository
from app.repositories.case_repository import CaseRepository
from app.repositories.document_repository import DocumentRepository
from app.repositories.entity_repository import EntityRepository
from app.repositories.relationship_repository import RelationshipRepository
from app.services.audit_service import AuditService
from app.services.case_service import CaseService
from app.services.document_service import DocumentService
from app.services.entity_service import EntityService
from app.services.relationship_service import RelationshipService


def create_app(
    settings: Settings | None = None,
    database: Any | None = None,
    *,
    entity_repo: EntityRepository | None = None,
    relationship_repo: RelationshipRepository | None = None,
    case_repo: CaseRepository | None = None,
    document_repo: DocumentRepository | None = None,
    audit_repo: AuditRepository | None = None,
) -> FastAPI:
    app_settings = settings or get_settings()
    app_db = database or db_manager
    resolved_audit_repo = audit_repo or AuditRepository()
    resolved_entity_repo = entity_repo or EntityRepository()
    resolved_rel_repo = relationship_repo or RelationshipRepository()
    resolved_case_repo = case_repo or CaseRepository()
    resolved_doc_repo = document_repo or DocumentRepository()

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        if hasattr(app_db, "connect"):
            await app_db.connect()
        yield
        if hasattr(app_db, "dispose"):
            await app_db.dispose()

    app = FastAPI(
        title=app_settings.app_name,
        version="0.1.0",
        lifespan=lifespan,
    )
    app.add_middleware(
        CORSMiddleware,
        allow_origins=app_settings.cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
        allow_headers=["X-Tenant-Id", "X-Actor-Id", "X-Actor-Role", "X-Correlation-Id", "Content-Type"],
    )
    register_exception_handlers(app)

    app.state.settings = app_settings
    app.state.db = app_db
    app.state.entity_service = EntityService(app_db, resolved_entity_repo, resolved_audit_repo)
    app.state.relationship_service = RelationshipService(app_db, resolved_rel_repo, resolved_audit_repo)
    app.state.case_service = CaseService(
        app_db,
        resolved_case_repo,
        resolved_entity_repo,
        resolved_audit_repo,
    )
    app.state.document_service = DocumentService(app_db, resolved_doc_repo, resolved_audit_repo)
    app.state.audit_service = AuditService(app_db, resolved_audit_repo)

    app.include_router(health_router)
    app.include_router(api_v1_router)
    return app


app = create_app()
