"""Behavior tests for hybrid retrieval (relational + vector + graph)."""

import pytest
from naf_sdk.contracts import AgentScope, MemoryItem, MemoryScope
from naf_sdk.memory.embeddings import DeterministicEmbeddingProvider
from naf_sdk.memory.search import hybrid_search
from naf_sdk.memory.services import InMemoryGraphMemoryAdapter
from naf_sdk.memory.store import InMemoryMemoryStore, MemorySearchFilters, MemorySearchOptions

pytestmark = pytest.mark.unit

EMBED_DIM = 32


def _item(item_id: str, content: str) -> MemoryItem:
    return MemoryItem(
        id=item_id,
        tenant_id="napse",
        repo_id="naf-sdk",
        scope=MemoryScope.SYSTEM,
        title=item_id,
        content=content,
        summary=content,
        source="test",
        agent_scope=AgentScope.SHARED,
    )


class StubVector:
    def __init__(self, items: tuple[MemoryItem, ...]) -> None:
        self._items = items
        self.vectors: list[tuple[float, ...]] = []

    def search(self, query, filters=None, options=None, vector=(0.0,)):
        self.vectors.append(vector)
        return self._items


def test_hybrid_search_merges_sources_in_order_and_dedupes():
    relational = _item("rel_1", "hybrid memory wiring relational")
    semantic = _item("vec_1", "semantic only hit")
    neighbor = _item("graph_1", "pulled via graph relation")
    store = InMemoryMemoryStore([relational, neighbor])
    vector = StubVector((semantic, relational))  # relational repeated → must dedupe
    graph = InMemoryGraphMemoryAdapter()
    graph.link("rel_1", "depends_on", "graph_1")
    embedder = DeterministicEmbeddingProvider(EMBED_DIM)

    result = hybrid_search(
        "hybrid memory wiring",
        store=store,
        embedder=embedder,
        vector=vector,
        graph=graph,
        filters=MemorySearchFilters(tenant_id="napse"),
        options=MemorySearchOptions(limit=10),
    )
    ids = [item.id for item in result]

    assert ids == ["rel_1", "vec_1", "graph_1"]
    assert vector.vectors and len(vector.vectors[0]) == EMBED_DIM  # real query embedding passed


def test_hybrid_search_relational_only_without_optional_adapters():
    store = InMemoryMemoryStore([_item("rel_1", "graphify maps the repo")])

    result = hybrid_search("graphify", store=store, options=MemorySearchOptions(limit=5))

    assert [item.id for item in result] == ["rel_1"]


def test_hybrid_search_degrades_when_vector_raises():
    class Boom:
        def search(self, query, filters=None, options=None, vector=(0.0,)):
            raise RuntimeError("qdrant down")

    store = InMemoryMemoryStore([_item("rel_1", "resilient relational hit")])

    result = hybrid_search(
        "resilient",
        store=store,
        embedder=DeterministicEmbeddingProvider(16),
        vector=Boom(),
        options=MemorySearchOptions(limit=5),
    )

    assert [item.id for item in result] == ["rel_1"]
