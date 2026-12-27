from typing import Any
from fastapi import APIRouter, Request

from app.core.config import get_settings
from app.core.errors import ServiceUnavailableError

router = APIRouter(tags=["health"])


@router.get("/health")
@router.get("/api/v1/health")
async def healthcheck(request: Request) -> dict[str, Any]:
    settings = getattr(request.app.state, "settings", None) or get_settings()
    db_status = await request.app.state.db.check_health()
    return {
        "status": "ok" if db_status["connected"] else "degraded",
        "service": settings.app_name,
        "environment": settings.env,
        "database": db_status,
        "ai_mode": settings.ai_mode,
        "external_ai_allowed": settings.allow_external_ai_api,
    }


@router.get("/health/db")
async def database_healthcheck(request: Request) -> dict[str, Any]:
    db_status = await request.app.state.db.check_health()
    if not db_status["connected"]:
        raise ServiceUnavailableError("Database is not reachable")
    return {"status": "ok", "database": db_status}
