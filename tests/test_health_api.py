import asyncio
from types import SimpleNamespace
from typing import Any

from app.api.health import healthcheck
from app.core.config import Settings
from app.main import create_app


class FakeDatabaseManager:
    def __init__(self, connected: bool, error: str | None = None) -> None:
        self._connected = connected
        self._error = error

    async def check_health(self) -> dict[str, Any]:
        return {"connected": self._connected, "error": self._error}

    async def dispose(self) -> None:
        return None


def test_healthcheck_reports_ok_when_database_is_connected() -> None:
    app = create_app(
        settings=Settings(),
        database=FakeDatabaseManager(connected=True),
    )
    request = SimpleNamespace(app=app)
    payload = asyncio.run(healthcheck(request))
    assert payload["status"] == "ok"
    assert payload["service"] == "AUREVION"
    assert payload["database"]["connected"] is True
    assert payload["external_ai_allowed"] is False


def test_healthcheck_reports_degraded_when_database_is_offline() -> None:
    app = create_app(
        settings=Settings(),
        database=FakeDatabaseManager(connected=False, error="ConnectionRefusedError"),
    )
    request = SimpleNamespace(app=app)
    payload = asyncio.run(healthcheck(request))
    assert payload["status"] == "degraded"
    assert payload["database"]["connected"] is False
    assert payload["database"]["error"] == "ConnectionRefusedError"
