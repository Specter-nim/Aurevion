from fastapi import APIRouter

from app.api.v1.agents import router as agents_router
from app.api.v1.audit_logs import router as audit_logs_router
from app.api.v1.auth import router as auth_router
from app.api.v1.cases import router as cases_router
from app.api.v1.documents import router as documents_router
from app.api.v1.entities import router as entities_router
from app.api.v1.graph import router as graph_router
from app.api.v1.relationships import router as relationships_router
from app.api.v1.search import router as search_router

api_v1_router = APIRouter(prefix="/api/v1")
api_v1_router.include_router(auth_router)
api_v1_router.include_router(entities_router)
api_v1_router.include_router(relationships_router)
api_v1_router.include_router(cases_router)
api_v1_router.include_router(documents_router)
api_v1_router.include_router(graph_router)
api_v1_router.include_router(search_router)
api_v1_router.include_router(agents_router)
api_v1_router.include_router(audit_logs_router)
