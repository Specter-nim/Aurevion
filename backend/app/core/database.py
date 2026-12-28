from contextlib import asynccontextmanager
from typing import Any, AsyncIterator
from uuid import UUID

from app.core.config import Settings, get_settings
from app.core.errors import ServiceUnavailableError


class DatabaseManager:
    def __init__(self, settings: Settings | None = None) -> None:
        self._settings = settings or get_settings()
        self._pool: Any | None = None

    @property
    def pool(self) -> Any | None:
        return self._pool

    async def connect(self) -> None:
        if self._pool is not None:
            return
        try:
            import asyncpg
        except ImportError:
            self._pool = None
            return
        try:
            self._pool = await asyncpg.create_pool(
                dsn=self._settings.asyncpg_dsn,
                min_size=self._settings.db_pool_min_size,
                max_size=self._settings.db_pool_max_size,
                command_timeout=15.0,
            )
        except Exception:
            self._pool = None

    async def dispose(self) -> None:
        if self._pool is not None:
            await self._pool.close()
            self._pool = None

    @asynccontextmanager
    async def connection(self, tenant_id: UUID | None = None) -> AsyncIterator[Any]:
        if self._pool is None:
            await self.connect()
        if self._pool is None:
            raise ServiceUnavailableError("Database connection pool is unavailable")
        async with self._pool.acquire() as conn:
            if tenant_id is not None:
                async with conn.transaction():
                    await conn.execute(
                        "SELECT set_config('app.current_tenant_id', $1, true)",
                        str(tenant_id),
                    )
                    yield conn
            else:
                yield conn

    @asynccontextmanager
    async def transaction(self, tenant_id: UUID | None = None) -> AsyncIterator[Any]:
        if self._pool is None:
            await self.connect()
        if self._pool is None:
            raise ServiceUnavailableError("Database connection pool is unavailable")
        async with self._pool.acquire() as conn:
            async with conn.transaction():
                if tenant_id is not None:
                    await conn.execute(
                        "SELECT set_config('app.current_tenant_id', $1, true)",
                        str(tenant_id),
                    )
                yield conn

    async def check_health(self) -> dict[str, Any]:
        if self._pool is None:
            await self.connect()
        if self._pool is None:
            return {"connected": False, "error": "PoolUnavailable"}
        try:
            async with self._pool.acquire() as conn:
                value = await conn.fetchval("SELECT 1")
                return {
                    "connected": value == 1,
                    "error": None,
                    "pool_min": self._settings.db_pool_min_size,
                    "pool_max": self._settings.db_pool_max_size,
                }
        except Exception as exc:
            return {"connected": False, "error": type(exc).__name__}


db_manager = DatabaseManager()
