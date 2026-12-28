import hashlib
import math
import re
from typing import Protocol

import httpx

from app.core.errors import BadRequestError, ServiceUnavailableError


TOKEN_PATTERN = re.compile(r"[a-zA-Z0-9áéíóúÁÉÍÓÚñÑüÜ]+")


class EmbeddingProvider(Protocol):
    provider_name: str
    model_name: str
    model_version: str
    dimensions: int
    is_local: bool

    async def embed_text(self, text: str) -> list[float]:
        ...


def normalize_l2(values: list[float]) -> list[float]:
    norm = math.sqrt(sum(val * val for val in values))
    if norm == 0.0:
        out = [0.0] * len(values)
        if out:
            out[0] = 1.0
        return out
    if abs(norm - 1.0) <= 1e-4:
        return [round(float(val), 6) for val in values]
    return [round(float(val) / norm, 6) for val in values]


class DeterministicHashEmbeddingProvider:
    provider_name: str = "deterministic"
    is_local: bool = True

    def __init__(
        self,
        model_name: str = "deterministic-hash-768",
        model_version: str = "v1",
        dimensions: int = 768,
    ) -> None:
        self.model_name = model_name
        self.model_version = model_version
        self.dimensions = dimensions

    async def embed_text(self, text: str) -> list[float]:
        tokens = [tok.lower() for tok in TOKEN_PATTERN.findall(text)]
        if not tokens:
            tokens = ["empty"]
        vec = [0.0] * self.dimensions
        for token in tokens:
            digest = hashlib.blake2b(token.encode("utf-8"), digest_size=16).digest()
            for offset in range(0, 16, 4):
                bucket = int.from_bytes(digest[offset : offset + 2], "big") % self.dimensions
                sign = 1.0 if digest[offset + 2] % 2 == 0 else -1.0
                weight = 1.0 + (digest[offset + 3] / 255.0)
                vec[bucket] += sign * weight
        return normalize_l2(vec)


class OllamaEmbeddingProvider:
    provider_name: str = "ollama"
    is_local: bool = True

    def __init__(
        self,
        base_url: str = "http://127.0.0.1:11434",
        model_name: str = "nomic-embed-text",
        model_version: str = "latest",
        dimensions: int = 768,
        timeout_seconds: float = 120.0,
        keep_alive: str = "10m",
    ) -> None:
        self.base_url = base_url.rstrip("/")
        self.model_name = model_name
        self.model_version = model_version
        self.dimensions = dimensions
        self.timeout_seconds = timeout_seconds
        self.keep_alive = keep_alive

    async def embed_text(self, text: str) -> list[float]:
        try:
            async with httpx.AsyncClient(timeout=self.timeout_seconds) as client:
                response = await client.post(
                    f"{self.base_url}/api/embed",
                    json={
                        "model": self.model_name,
                        "input": text,
                        "keep_alive": self.keep_alive,
                    },
                )
        except httpx.HTTPError as exc:
            raise ServiceUnavailableError("Local Ollama embedding service is unavailable") from exc

        if response.status_code >= 400:
            raise ServiceUnavailableError("Local Ollama embedding service returned an error")

        try:
            payload = response.json()
            embeddings = payload.get("embeddings")
            if isinstance(embeddings, list) and embeddings and isinstance(embeddings[0], list):
                raw_vector = embeddings[0]
            elif isinstance(payload.get("embedding"), list):
                raw_vector = payload["embedding"]
            else:
                raise ValueError("Missing embedding vector")
            vector = [float(x) for x in raw_vector]
        except (ValueError, TypeError) as exc:
            raise ServiceUnavailableError("Local Ollama embedding service returned malformed data") from exc

        if len(vector) != self.dimensions:
            raise BadRequestError(
                f"Embedding dimension mismatch: expected {self.dimensions}, received {len(vector)}"
            )

        return normalize_l2(vector)


def format_pgvector(values: list[float]) -> str:
    return "[" + ",".join(f"{val:.6f}" for val in values) + "]"
