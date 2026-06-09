"""Integration smoke for the four NAF Memory stores against Docker Compose.

Requires `infra/compose` services up and migrations applied (`alembic upgrade
head`) so Row Level Security is active for the Postgres isolation check.
"""

from __future__ import annotations

import os

import pytest
from naf_connectors.neo4j import Neo4jGraphMemoryAdapter
from naf_connectors.qdrant import QdrantMemoryStore
from naf_connectors.redis import RedisSessionCache
from naf_sdk.contracts import AgentScope, MemoryItem, MemoryScope
from naf_sdk.memory.embeddings import DeterministicEmbeddingProvider
from naf_sdk.memory.store import MemorySearchOptions, PostgresMemoryStore

pytestmark = pytest.mark.integration

DSN = os.environ.get("NAF_DATABASE_URL", "postgresql://naf:naf@localhost:5432/naf")
REDIS_URL = os.environ.get("NAF_REDIS_URL", "redis://localhost:6379/0")
QDRANT_URL = os.environ.get("NAF_QDRANT_URL", "http://localhost:6333")
NEO4J_URL = os.environ.get("NAF_NEO4J_URL", "bolt://localhost:7687")


def _item(item_id: str, tenant_id: str, content: str) -> MemoryItem:
    return MemoryItem(
        id=item_id,
        tenant_id=tenant_id,
        repo_id="naf-sdk",
        scope=MemoryScope.SYSTEM,
        title=item_id,
        content=content,
        summary=content,
        source="integration",
        agent_scope=AgentScope.SHARED,
    )


def test_postgres_roundtrip_and_rls_isolation(services_up):
    store_a = PostgresMemoryStore(DSN, tenant_id="itest-a")
    store_b = PostgresMemoryStore(DSN, tenant_id="itest-b")
    store_a.ensure_schema()
    store_a.upsert([_item("rls_itest", "itest-a", "tenant a only")])
    try:
        assert store_a.get_by_id("rls_itest") is not None
        # RLS must hide tenant-a's row from a tenant-b session.
        assert store_b.get_by_id("rls_itest") is None
    finally:
        store_a.delete(["rls_itest"])


def test_redis_cache_and_lock(services_up):
    cache = RedisSessionCache.from_url(REDIS_URL, namespace="naf-itest")
    cache.set("k", {"v": 1})
    assert cache.get("k") == {"v": 1}
    cache.delete("k")
    assert cache.acquire_lock("lock", "owner-a") is True
    assert cache.acquire_lock("lock", "owner-b") is False
    assert cache.release_lock("lock", "owner-a") is True


def test_qdrant_upsert_and_search(services_up):
    embedder = DeterministicEmbeddingProvider(64)
    store = QdrantMemoryStore(url=QDRANT_URL, collection="naf_itest", vector_size=64)
    store.ensure_collection()
    item = _item("q_itest", "napse", "qdrant integration vector search")
    vector = embedder.embed([item.content])[0]
    store.upsert([item], {"q_itest": vector})
    results = store.search(item.content, options=MemorySearchOptions(limit=3), vector=vector)
    assert any(result.id == "q_itest" for result in results)


def test_neo4j_link_and_neighbors(services_up):
    adapter = Neo4jGraphMemoryAdapter.from_url(NEO4J_URL)
    adapter.link("ep_itest", "summarizes", "mission_itest")
    assert "mission_itest" in adapter.neighbors("ep_itest", "summarizes")
