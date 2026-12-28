import asyncio
import json
import math
from typing import Any

import httpx
import pytest

from app.core.config import Settings
from app.core.errors import BadRequestError, ServiceUnavailableError
from app.main import create_app
from app.providers.embeddings import (
    DeterministicHashEmbeddingProvider,
    OllamaEmbeddingProvider,
)
from app.providers.llm import (
    DeterministicKYCLLMProvider,
    OllamaLLMProvider,
)


class MockAsyncClient:
    def __init__(self, handler: Any, *args: Any, **kwargs: Any) -> None:
        self._handler = handler

    async def __aenter__(self) -> "MockAsyncClient":
        return self

    async def __aexit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        return None

    async def post(self, url: str, json: dict[str, Any] | None = None) -> httpx.Response:
        return self._handler(url, json or {})


def _sample_kyc_context() -> dict[str, Any]:
    return {
        "entity": {
            "id": "00000000-0000-0000-0000-000000000010",
            "entity_type": "supplier",
            "canonical_name": "Pacific Freight Ltd",
            "risk_level": 1,
        },
        "graph": {
            "nodes": [
                {"id": "1", "depth": 0, "risk_level": 1},
                {"id": "2", "depth": 1, "risk_level": 3},
            ],
            "edges": [{"id": "e1"}],
            "cycles_detected": 1,
            "depth_reached": 1,
        },
        "documents": [
            {"document_id": "d1", "title": "Sanctions Alert", "snippet": "<untrusted_evidence>High risk</untrusted_evidence>"}
        ],
    }


def test_ollama_embedding_provider_valid_invalid_dims_and_503(monkeypatch: pytest.MonkeyPatch) -> None:
    raw_vec = [2.0] * 768

    def ok_handler(url: str, body: dict[str, Any]) -> httpx.Response:
        assert url.endswith("/api/embed")
        assert body["model"] == "nomic-embed-text"
        assert body["keep_alive"] == "10m"
        return httpx.Response(200, json={"embeddings": [raw_vec]})

    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: MockAsyncClient(ok_handler, **kw))
    provider = OllamaEmbeddingProvider(timeout_seconds=120.0, keep_alive="10m")
    vec = asyncio.run(provider.embed_text("cumplimiento proveedor"))
    assert len(vec) == 768
    norm = math.sqrt(sum(v * v for v in vec))
    assert abs(norm - 1.0) < 1e-4

    def bad_dims_handler(url: str, body: dict[str, Any]) -> httpx.Response:
        return httpx.Response(200, json={"embeddings": [[0.1] * 384]})

    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: MockAsyncClient(bad_dims_handler, **kw))
    with pytest.raises(BadRequestError):
        asyncio.run(provider.embed_text("bad dims"))

    def timeout_handler(url: str, body: dict[str, Any]) -> httpx.Response:
        raise httpx.ConnectTimeout("timed out")

    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: MockAsyncClient(timeout_handler, **kw))
    with pytest.raises(ServiceUnavailableError):
        asyncio.run(provider.embed_text("timeout"))


def test_ollama_llm_provider_json_markdown_fallback_and_503(monkeypatch: pytest.MonkeyPatch) -> None:
    provider = OllamaLLMProvider(model_name="llama3.1:8b", timeout_seconds=120.0, keep_alive="10m")
    ctx = _sample_kyc_context()

    def clean_json_handler(url: str, body: dict[str, Any]) -> httpx.Response:
        assert url.endswith("/api/generate")
        assert body["keep_alive"] == "10m"
        return httpx.Response(
            200,
            json={
                "response": json.dumps(
                    {
                        "summary": "Circular ownership risk confirmed.",
                        "alerts": ["Cycle detected", "Sanctions match"],
                        "recommended_risk_level": 3,
                    }
                )
            },
        )

    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: MockAsyncClient(clean_json_handler, **kw))
    out1 = asyncio.run(provider.synthesize_kyc(ctx))
    assert out1["recommended_risk_level"] == 3
    assert len(out1["alerts"]) == 2

    def fenced_json_handler(url: str, body: dict[str, Any]) -> httpx.Response:
        wrapped = 'Here is the analysis:\n```json\n{"summary": "Fenced OK", "alerts": ["A1"], "recommended_risk_level": 2}\n```'
        return httpx.Response(200, json={"response": wrapped})

    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: MockAsyncClient(fenced_json_handler, **kw))
    out2 = asyncio.run(provider.synthesize_kyc(ctx))
    assert out2["summary"] == "Fenced OK"
    assert out2["recommended_risk_level"] == 2

    def unstructured_handler(url: str, body: dict[str, Any]) -> httpx.Response:
        return httpx.Response(200, json={"response": "Plain non-JSON narrative output"})

    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: MockAsyncClient(unstructured_handler, **kw))
    out3 = asyncio.run(provider.synthesize_kyc(ctx))
    assert "Structured fallback" in out3["summary"]
    assert out3["recommended_risk_level"] == 3

    def conn_error_handler(url: str, body: dict[str, Any]) -> httpx.Response:
        raise httpx.ConnectError("connection refused")

    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: MockAsyncClient(conn_error_handler, **kw))
    with pytest.raises(ServiceUnavailableError):
        asyncio.run(provider.synthesize_kyc(ctx))


def test_settings_provider_factory_switches_between_deterministic_and_ollama() -> None:
    app_default = create_app(settings=Settings())
    assert isinstance(app_default.state.embedding_service.provider, DeterministicHashEmbeddingProvider)
    assert isinstance(app_default.state.agent_service._orchestrator.llm_provider, DeterministicKYCLLMProvider)

    ollama_settings = Settings(
        embedding_provider="ollama",
        llm_provider="ollama",
        ollama_base_url="http://127.0.0.1:11434",
        ollama_embed_model="nomic-embed-text",
        ollama_model="llama3.1:8b",
        ollama_timeout_seconds=120.0,
        ollama_keep_alive="10m",
    )
    app_ollama = create_app(settings=ollama_settings)
    emb = app_ollama.state.embedding_service.provider
    llm = app_ollama.state.agent_service._orchestrator.llm_provider
    assert isinstance(emb, OllamaEmbeddingProvider)
    assert isinstance(llm, OllamaLLMProvider)
    assert emb.is_local is True
    assert llm.is_local is True
    assert emb.timeout_seconds == 120.0
    assert llm.timeout_seconds == 120.0
    assert emb.keep_alive == "10m"
    assert llm.keep_alive == "10m"
