"""Behavior tests for NAF Memory embedding providers."""

import math

import pytest
from naf_sdk.memory.embeddings import (
    DeterministicEmbeddingProvider,
    HttpEmbeddingProvider,
    build_embedding_provider,
)
from naf_sdk.memory.factory import MemorySettings

pytestmark = pytest.mark.unit

DIM = 64


def test_deterministic_provider_is_stable_and_dimensioned():
    a = DeterministicEmbeddingProvider(DIM)
    b = DeterministicEmbeddingProvider(DIM)

    (vector,) = a.embed(["graphify maps the repository"])
    (again,) = b.embed(["graphify maps the repository"])

    assert len(vector) == DIM
    assert vector == again


def test_deterministic_provider_normalizes_and_separates_content():
    provider = DeterministicEmbeddingProvider(128)

    (vector,) = provider.embed(["memory wiring"])
    (other,) = provider.embed(["totally different subject matter"])

    assert math.isclose(math.sqrt(sum(v * v for v in vector)), 1.0, rel_tol=1e-9)
    assert vector != other


def test_deterministic_provider_handles_empty_text():
    (vector,) = DeterministicEmbeddingProvider(16).embed([""])

    assert math.isclose(math.sqrt(sum(v * v for v in vector)), 1.0, rel_tol=1e-9)


class FakeEmbeddingTransport:
    def __init__(self) -> None:
        self.payloads: list[dict[str, object]] = []

    def request(self, payload: dict[str, object]) -> dict[str, object]:
        self.payloads.append(payload)
        return {"data": [{"embedding": [0.1, 0.2, 0.3]}]}


def test_http_provider_parses_embedding_rows():
    transport = FakeEmbeddingTransport()
    provider = HttpEmbeddingProvider(
        url="http://embeddings.local/embeddings",
        model="m",
        dimensions=3,
        transport=transport,
    )

    vectors = provider.embed(["hello"])

    assert vectors == ((0.1, 0.2, 0.3),)
    assert transport.payloads[0]["input"] == ["hello"]


def test_build_embedding_provider_selects_by_settings():
    local = build_embedding_provider(MemorySettings(embedding_dim=32))
    remote = build_embedding_provider(
        MemorySettings(embeddings_url="http://embeddings.local/embeddings", embedding_dim=32)
    )

    assert isinstance(local, DeterministicEmbeddingProvider)
    assert isinstance(remote, HttpEmbeddingProvider)
