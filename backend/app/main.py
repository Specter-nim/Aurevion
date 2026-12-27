from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI

from app.api.health import router as health_router
from app.core.config import Settings, get_settings
from app.core.database import DatabaseManager, db_manager


def create_app(
    settings: Settings | None = None,
    database: DatabaseManager | None = None,
) -> FastAPI:
    app_settings = settings or get_settings()
    app_db = database or db_manager

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        app.state.settings = app_settings
        app.state.db = app_db
        yield
        await app_db.dispose()

    app = FastAPI(
        title=app_settings.app_name,
        version="0.1.0",
        lifespan=lifespan,
    )
    app.state.settings = app_settings
    app.state.db = app_db
    app.include_router(health_router)
    return app


app = create_app()
