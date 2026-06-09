"""Tests for memory wiring (vector merge + validation report) in the graph."""

import json

import pytest
from naf_sdk.contracts import AgentScope, MemoryItem, MemoryItemKind, MemoryScope
from naf_sdk.memory.embeddings import DeterministicEmbeddingProvider
from naf_sdk.memory.services import InMemoryGraphMemoryAdapter, InMemorySessionCache
from naf_sdk.memory.store import InMemoryMemoryStore
from naf_sdk.runtime.coding_agent import create_coding_agent_graph

pytestmark = pytest.mark.unit


class StubVectorStore:
    """Records queries and returns canned semantic hits regardless of filters."""

    def __init__(self, items: tuple[MemoryItem, ...]) -> None:
        self._items = items
        self.queries: list[str] = []

    def search(self, query, filters=None, options=None, vector=(0.0,)):
        self.queries.append(query)
        return self._items

    def ensure_collection(self, dimension=None, distance="Cosine"):
        return None

    def upsert(self, items, embeddings=None):
        return None


def _doc(item_id: str, content: str, kind: MemoryItemKind = MemoryItemKind.DOC) -> MemoryItem:
    return MemoryItem(
        id=item_id,
        tenant_id="napse",
        repo_id="naf-sdk",
        scope=MemoryScope.SYSTEM,
        kind=kind,
        title=item_id,
        content=content,
        summary=content,
        source="test",
        agent_scope=AgentScope.SHARED,
    )


def _invoke(graph):
    return graph.invoke(
        {
            "mission": {
                "id": "mission-x",
                "title": "Wire memory",
                "objective": "wire memory stores",
                "tenantId": "napse",
                "repoId": "naf-sdk",
            },
            "task": {"objective": "wire memory stores"},
            "errors": [],
            "nextActions": [],
        }
    )


def test_graph_merges_vector_results_into_retrieval(tmp_path):
    store = InMemoryMemoryStore([_doc("rel_1", "relational wire memory")])
    vector = StubVectorStore((_doc("vec_1", "semantic only"),))
    graph = create_coding_agent_graph(
        root=tmp_path,
        memory_store=store,
        vector_store=vector,
        embedder=DeterministicEmbeddingProvider(16),
    )

    result = _invoke(graph)

    ids = {entry["id"] for entry in result["retrievedMemory"]}
    assert "vec_1" in ids
    assert vector.queries


def test_graph_persists_validation_report_for_completed_mission(tmp_path):
    completed = _doc("mission_done", "done", kind=MemoryItemKind.MISSION).model_copy(
        update={"metadata": {"lifecycle_status": "done"}}
    )
    store = InMemoryMemoryStore([completed])
    graph = create_coding_agent_graph(root=tmp_path, memory_store=store)

    _invoke(graph)

    report_path = tmp_path / ".napse/memory/validation/mission-x.json"
    assert report_path.exists()
    payload = json.loads(report_path.read_text(encoding="utf-8"))
    assert "mission_done" in payload["deleted_ids"]


class RecordingVectorStore:
    """Vector store that records ensure_collection + upsert and searches empty."""

    def __init__(self) -> None:
        self.ensured: list[int | None] = []
        self.upserts: list[tuple[tuple[str, ...], dict[str, tuple[float, ...]]]] = []

    def search(self, query, filters=None, options=None, vector=(0.0,)):
        return ()

    def ensure_collection(self, dimension=None, distance="Cosine"):
        self.ensured.append(dimension)

    def upsert(self, items, embeddings=None):
        self.upserts.append((tuple(item.id for item in items), embeddings or {}))


def test_graph_consumes_lock_graph_relations_and_episode_embedding(tmp_path):
    store = InMemoryMemoryStore([_doc("rel_1", "relational wire memory")])
    vector = RecordingVectorStore()
    cache = InMemorySessionCache()
    graph_memory = InMemoryGraphMemoryAdapter()
    embedder = DeterministicEmbeddingProvider(32)

    graph = create_coding_agent_graph(
        root=tmp_path,
        memory_store=store,
        vector_store=vector,
        cache=cache,
        graph_memory=graph_memory,
        embedder=embedder,
    )
    _invoke(graph)

    # lock released at episode write → a different owner can now acquire it
    assert cache.acquire_lock("mission:mission-x", "another-writer") is True
    # episode→mission relation recorded in the graph
    assert "mission-x" in graph_memory.neighbors("episode_mission-x", "summarizes")
    # episode embedded into the vector store with the embedder's dimension
    assert vector.ensured == [32]
    assert any("episode_mission-x" in ids for ids, _ in vector.upserts)
