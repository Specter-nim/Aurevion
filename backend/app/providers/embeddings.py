import hashlib
import math
import re
from typing import Protocol


TOKEN_PATTERN = re.compile(r"[a-zA-Z0-9áéíóúÁÉÍÓÚñÑüÜ]+")


class EmbeddingProvider(Protocol):
    model_name: str
    model_version: str
    dimensions: int

    async def embed_text(self, text: str) -> list[float]:
        ...


class DeterministicHashEmbeddingProvider:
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
        norm = math.sqrt(sum(val * val for val in vec))
        if norm == 0.0:
            vec[0] = 1.0
            return vec
        return [round(val / norm, 6) for val in vec]


def format_pgvector(values: list[float]) -> str:
    return "[" + ",".join(f"{val:.6f}" for val in values) + "]"
