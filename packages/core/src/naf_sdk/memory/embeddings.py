"""Embedding providers for NAF Memory semantic retrieval.

Responsibility: turn text into vectors for Qdrant upsert/search without binding
the kernel to a single provider. The deterministic provider is the default —
content-derived, dependency-free and stable across processes — so local runs and
tests get non-degenerate vectors. A configured ``HttpEmbeddingProvider`` (an
OpenAI-compatible ``/embeddings`` endpoint) is used only when ``NAF_EMBEDDINGS_URL``
is set.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
from collections.abc import Sequence
from dataclasses import dataclass
from typing import Protocol, cast
from urllib import request

from naf_sdk.memory.factory import MemorySettings

_TOKEN_RE = re.compile(r"[a-z0-9]+")


class EmbeddingProvider(Protocol):
    """Vectorizes text for semantic memory."""

    dimensions: int

    def embed(self, texts: Sequence[str]) -> tuple[tuple[float, ...], ...]: ...


class DeterministicEmbeddingProvider:
    """Hashing bag-of-tokens embeddings: stable, content-derived, no dependency."""

    def __init__(self, dimensions: int = 256) -> None:
        self.dimensions = dimensions

    def embed(self, texts: Sequence[str]) -> tuple[tuple[float, ...], ...]:
        return tuple(self._embed_one(text) for text in texts)

    def _embed_one(self, text: str) -> tuple[float, ...]:
        vector = [0.0] * self.dimensions
        for token in _TOKEN_RE.findall(text.casefold()):
            digest = hashlib.blake2b(token.encode("utf-8"), digest_size=8).digest()
            bucket = int.from_bytes(digest, "big")
            vector[bucket % self.dimensions] += 1.0 if (bucket >> 1) & 1 else -1.0
        norm = math.sqrt(sum(value * value for value in vector))
        if norm == 0.0:
            vector[0] = 1.0
            norm = 1.0
        return tuple(value / norm for value in vector)


class EmbeddingTransport(Protocol):
    def request(self, payload: dict[str, object]) -> dict[str, object]: ...


@dataclass(frozen=True)
class _HttpEmbeddingTransport:
    """stdlib transport for an OpenAI-compatible embeddings endpoint."""

    url: str
    api_key: str | None = None
    timeout: float = 30.0

    def request(self, payload: dict[str, object]) -> dict[str, object]:
        body = json.dumps(payload).encode("utf-8")
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        req = request.Request(self.url, data=body, headers=headers, method="POST")
        with request.urlopen(req, timeout=self.timeout) as response:
            return json.loads(response.read().decode("utf-8"))


@dataclass
class HttpEmbeddingProvider:
    """Embeddings via an OpenAI-compatible endpoint; transport is injectable."""

    url: str
    model: str
    dimensions: int
    api_key: str | None = None
    transport: EmbeddingTransport | None = None

    def embed(self, texts: Sequence[str]) -> tuple[tuple[float, ...], ...]:
        transport = self.transport or _HttpEmbeddingTransport(self.url, self.api_key)
        response = transport.request({"model": self.model, "input": list(texts)})
        data = response.get("data", [])
        rows = data if isinstance(data, list) else []
        vectors: list[tuple[float, ...]] = []
        for row in rows:
            embedding = row.get("embedding") if isinstance(row, dict) else None
            if isinstance(embedding, list):
                vectors.append(tuple(float(value) for value in embedding))
        return tuple(vectors)


def build_embedding_provider(settings: MemorySettings | None = None) -> EmbeddingProvider:
    """Return the configured embedding provider (deterministic by default)."""

    settings = settings or MemorySettings.from_env()
    if settings.embeddings_url:
        return cast(
            EmbeddingProvider,
            HttpEmbeddingProvider(
                url=settings.embeddings_url,
                model=settings.embeddings_model,
                dimensions=settings.embedding_dim,
                api_key=settings.embeddings_api_key,
            ),
        )
    return DeterministicEmbeddingProvider(settings.embedding_dim)
