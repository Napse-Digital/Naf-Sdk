"""Behavior tests for the four-store NAF Memory composition."""

import pytest
from naf_connectors import build_memory_components
from naf_connectors.neo4j import Neo4jGraphMemoryAdapter
from naf_connectors.qdrant import QdrantMemoryStore
from naf_connectors.redis import RedisSessionCache
from naf_sdk.memory import (
    DeterministicEmbeddingProvider,
    InMemoryGraphMemoryAdapter,
    InMemoryMemoryStore,
    InMemorySessionCache,
    MemorySettings,
)

pytestmark = pytest.mark.unit

EXPECTED_DIM = 128


def test_components_default_to_in_memory_fallbacks():
    components = build_memory_components(MemorySettings())

    assert isinstance(components.store, InMemoryMemoryStore)
    assert components.vector is None
    assert isinstance(components.cache, InMemorySessionCache)
    assert isinstance(components.graph, InMemoryGraphMemoryAdapter)
    assert isinstance(components.embedder, DeterministicEmbeddingProvider)


def test_components_select_remote_adapters_when_configured():
    settings = MemorySettings(
        qdrant_url="http://qdrant.local",
        redis_url="redis://redis.local",
        neo4j_url="bolt://neo4j.local",
        embedding_dim=EXPECTED_DIM,
    )

    components = build_memory_components(settings)

    assert isinstance(components.vector, QdrantMemoryStore)
    assert isinstance(components.cache, RedisSessionCache)
    assert isinstance(components.graph, Neo4jGraphMemoryAdapter)
    assert components.vector.vector_size == components.embedder.dimensions == EXPECTED_DIM
