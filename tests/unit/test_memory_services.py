"""Unit tests for bootstrap memory service contracts.

Responsibility: verify deterministic in-memory adapters before concrete
Postgres, Redis, Qdrant and Neo4j implementations are authorized.
"""

import pytest
from naf_sdk.contracts import MemoryItem, MemoryScope
from naf_sdk.memory import MemoryQuery, create_default_memory_service, planned_memory_backends

pytestmark = pytest.mark.unit


def test_planned_memory_backends_match_four_store_architecture():
    backends = planned_memory_backends()

    assert [backend.id for backend in backends] == ["postgres", "redis", "qdrant", "neo4j"]
    assert backends[0].role == "source_of_truth"
    assert "locks" in backends[1].responsibilities


def test_memory_service_remembers_recalls_and_relates_items():
    service = create_default_memory_service()
    item = MemoryItem(
        id="mem_1",
        scope=MemoryScope.TENANT,
        content="contract-first frontend",
        source="test",
        metadata={"tenant": "acme"},
    )

    service.remember(item, embedding=(0.1, 0.2))
    service.relate("mem_1", "supports", "workflow_1")

    recalled = service.recall(MemoryQuery(text="frontend", scope=MemoryScope.TENANT))

    assert recalled == (item,)
    assert service.related("mem_1", "supports") == ("workflow_1",)


def test_session_cache_lock_is_owner_scoped():
    service = create_default_memory_service()

    assert service.cache.acquire_lock("task", "codex") is True
    assert service.cache.acquire_lock("task", "claude") is False
    assert service.cache.release_lock("task", "claude") is False
    assert service.cache.release_lock("task", "codex") is True
