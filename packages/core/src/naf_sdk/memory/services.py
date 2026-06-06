"""Datastore-agnostic memory contracts and in-memory test adapters.

Responsibility: define how the framework splits memory across Postgres,
Redis, Qdrant and Neo4j without binding the first runtime slice to concrete
drivers or infrastructure clients.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from typing import Protocol

from naf_sdk.contracts import MemoryItem, MemoryScope


@dataclass(frozen=True)
class MemoryBackend:
    """Planned backend role in the four-store memory architecture."""

    id: str
    engine: str
    role: str
    responsibilities: tuple[str, ...]


@dataclass(frozen=True)
class MemoryQuery:
    """Structured memory lookup shared by API, CLI, MCP and agents."""

    text: str | None = None
    scope: MemoryScope | None = None
    metadata: Mapping[str, object] = field(default_factory=dict)
    limit: int = 10


class MemoryRepository(Protocol):
    """Source-of-truth persistence for MemoryItem records."""

    def put(self, item: MemoryItem) -> MemoryItem: ...

    def get(self, item_id: str) -> MemoryItem | None: ...

    def search(self, query: MemoryQuery) -> tuple[MemoryItem, ...]: ...


class VectorMemoryAdapter(Protocol):
    """Semantic memory adapter for embeddings/vector search."""

    def upsert(self, item: MemoryItem, embedding: tuple[float, ...] = ()) -> None: ...

    def search(self, query: MemoryQuery) -> tuple[str, ...]: ...


class GraphMemoryAdapter(Protocol):
    """Relationship memory adapter for graph context and GraphRAG."""

    def link(self, source_id: str, relation: str, target_id: str) -> None: ...

    def neighbors(self, item_id: str, relation: str | None = None) -> tuple[str, ...]: ...


class SessionCache(Protocol):
    """Short-lived session/cache/lock surface backed by Redis later."""

    def set(self, key: str, value: object) -> None: ...

    def get(self, key: str) -> object | None: ...

    def delete(self, key: str) -> None: ...

    def acquire_lock(self, key: str, owner: str) -> bool: ...

    def release_lock(self, key: str, owner: str) -> bool: ...


class InMemoryMemoryRepository:
    """Deterministic repository used by tests and local bootstrap flows."""

    def __init__(self, items: Iterable[MemoryItem] = ()) -> None:
        self._items: dict[str, MemoryItem] = {item.id: item for item in items}

    def put(self, item: MemoryItem) -> MemoryItem:
        self._items[item.id] = item
        return item

    def get(self, item_id: str) -> MemoryItem | None:
        return self._items.get(item_id)

    def search(self, query: MemoryQuery) -> tuple[MemoryItem, ...]:
        matches = list(self._items.values())
        if query.scope is not None:
            matches = [item for item in matches if item.scope == query.scope]
        if query.text:
            needle = query.text.casefold()
            matches = [item for item in matches if needle in item.content.casefold()]
        for key, value in query.metadata.items():
            matches = [item for item in matches if item.metadata.get(key) == value]
        return tuple(matches[: query.limit])


class InMemoryVectorMemoryAdapter:
    """Vector adapter stub that indexes item IDs without embedding math."""

    def __init__(self) -> None:
        self._index: dict[str, tuple[float, ...]] = {}

    def upsert(self, item: MemoryItem, embedding: tuple[float, ...] = ()) -> None:
        self._index[item.id] = embedding

    def search(self, query: MemoryQuery) -> tuple[str, ...]:
        return tuple(list(self._index)[: query.limit])


class InMemoryGraphMemoryAdapter:
    """Graph adapter stub for relation checks before Neo4j is wired."""

    def __init__(self) -> None:
        self._edges: dict[str, list[tuple[str, str]]] = {}

    def link(self, source_id: str, relation: str, target_id: str) -> None:
        self._edges.setdefault(source_id, []).append((relation, target_id))

    def neighbors(self, item_id: str, relation: str | None = None) -> tuple[str, ...]:
        edges = self._edges.get(item_id, [])
        if relation is not None:
            edges = [edge for edge in edges if edge[0] == relation]
        return tuple(target_id for _, target_id in edges)


class InMemorySessionCache:
    """Redis-shaped in-memory cache for tests, locks and local status."""

    def __init__(self) -> None:
        self._values: dict[str, object] = {}
        self._locks: dict[str, str] = {}

    def set(self, key: str, value: object) -> None:
        self._values[key] = value

    def get(self, key: str) -> object | None:
        return self._values.get(key)

    def delete(self, key: str) -> None:
        self._values.pop(key, None)

    def acquire_lock(self, key: str, owner: str) -> bool:
        current_owner = self._locks.get(key)
        if current_owner is not None and current_owner != owner:
            return False
        self._locks[key] = owner
        return True

    def release_lock(self, key: str, owner: str) -> bool:
        if self._locks.get(key) != owner:
            return False
        del self._locks[key]
        return True


@dataclass
class MemoryService:
    """Facade used by agents/API/CLI/MCP over memory stores."""

    repository: MemoryRepository
    vector: VectorMemoryAdapter
    graph: GraphMemoryAdapter
    cache: SessionCache

    def remember(self, item: MemoryItem, embedding: tuple[float, ...] = ()) -> MemoryItem:
        saved = self.repository.put(item)
        self.vector.upsert(saved, embedding)
        return saved

    def recall(self, query: MemoryQuery) -> tuple[MemoryItem, ...]:
        return self.repository.search(query)

    def relate(self, source_id: str, relation: str, target_id: str) -> None:
        self.graph.link(source_id, relation, target_id)

    def related(self, item_id: str, relation: str | None = None) -> tuple[str, ...]:
        return self.graph.neighbors(item_id, relation)


def create_default_memory_service() -> MemoryService:
    """Create the bootstrap memory service using in-memory adapters only."""

    return MemoryService(
        repository=InMemoryMemoryRepository(),
        vector=InMemoryVectorMemoryAdapter(),
        graph=InMemoryGraphMemoryAdapter(),
        cache=InMemorySessionCache(),
    )


def planned_memory_backends() -> tuple[MemoryBackend, ...]:
    """Return the authorized memory split without instantiating real clients."""

    return (
        MemoryBackend(
            id="postgres",
            engine="PostgreSQL",
            role="source_of_truth",
            responsibilities=("MemoryItem", "agents", "sessions", "workflows", "events"),
        ),
        MemoryBackend(
            id="redis",
            engine="Redis",
            role="short_lived_state",
            responsibilities=("session cache", "locks", "rate limit", "light queue"),
        ),
        MemoryBackend(
            id="qdrant",
            engine="Qdrant",
            role="semantic_retrieval",
            responsibilities=("embeddings", "vector search", "semantic memory"),
        ),
        MemoryBackend(
            id="neo4j",
            engine="Neo4j",
            role="relationship_context",
            responsibilities=("relations", "GraphRAG", "connected context"),
        ),
    )
