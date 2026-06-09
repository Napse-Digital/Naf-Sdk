"""Composition of NAF Memory components across the four-store split.

This module lives in ``naf_connectors`` (which depends on ``naf_sdk``) so it can
wire the relational source-of-truth store from core together with the Qdrant,
Redis and Neo4j adapters, each with a deterministic in-memory fallback. Postgres
remains the source of truth; remote adapters are opt-in via ``MemorySettings``.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path

from naf_sdk.memory import (
    EmbeddingProvider,
    InMemoryGraphMemoryAdapter,
    InMemorySessionCache,
    MemorySettings,
    MemoryStore,
    SessionCache,
    build_embedding_provider,
    build_memory_store,
)
from naf_sdk.memory.services import GraphMemoryAdapter

from naf_connectors.neo4j import Neo4jGraphMemoryAdapter
from naf_connectors.qdrant import QdrantMemoryStore
from naf_connectors.redis import RedisSessionCache

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class MemoryComponents:
    """Bundle of the memory surfaces handed to runtime/API/CLI."""

    store: MemoryStore
    vector: QdrantMemoryStore | None
    cache: SessionCache
    graph: GraphMemoryAdapter
    embedder: EmbeddingProvider


def build_vector_store(
    settings: MemorySettings, *, vector_size: int | None = None
) -> QdrantMemoryStore | None:
    """Build the Qdrant semantic adapter when an endpoint is configured."""

    if not settings.qdrant_url:
        return None
    return QdrantMemoryStore(
        url=settings.qdrant_url,
        collection=settings.qdrant_collection,
        vector_size=vector_size,
    )


def build_session_cache(settings: MemorySettings) -> SessionCache:
    """Build the Redis session cache when configured, else the in-memory fallback."""

    if settings.redis_url:
        try:
            return RedisSessionCache.from_url(settings.redis_url)
        except Exception as exc:
            logger.warning("Redis session cache unavailable (%s); using in-memory cache", exc)
    return InMemorySessionCache()


def build_graph_memory(settings: MemorySettings) -> GraphMemoryAdapter:
    """Build the Neo4j graph adapter when configured, else the in-memory fallback."""

    if settings.neo4j_url:
        try:
            return Neo4jGraphMemoryAdapter.from_url(settings.neo4j_url)
        except Exception as exc:
            logger.warning("Neo4j graph memory unavailable (%s); using in-memory graph", exc)
    return InMemoryGraphMemoryAdapter()


def build_memory_components(
    settings: MemorySettings | None = None,
    *,
    seed_root: str | Path | None = None,
) -> MemoryComponents:
    """Compose Postgres/Qdrant/Redis/Neo4j with in-memory fallbacks from settings."""

    settings = settings or MemorySettings.from_env()
    embedder = build_embedding_provider(settings)
    return MemoryComponents(
        store=build_memory_store(settings, seed_root=seed_root),
        vector=build_vector_store(settings, vector_size=embedder.dimensions),
        cache=build_session_cache(settings),
        graph=build_graph_memory(settings),
        embedder=embedder,
    )
