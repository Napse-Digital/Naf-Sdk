"""Hybrid retrieval over NAF Memory: relational + vector + graph.

Postgres (the relational ``MemoryStore``) stays the source of truth and is
ranked first; Qdrant adds semantic neighbours; Neo4j (the graph adapter) expands
one hop from the current hits. Each source is best-effort: if a remote store is
unavailable the others still return results.
"""

from __future__ import annotations

import logging
from collections.abc import Iterable
from typing import Protocol

from naf_sdk.contracts import MemoryItem
from naf_sdk.memory.embeddings import EmbeddingProvider
from naf_sdk.memory.services import GraphMemoryAdapter
from naf_sdk.memory.store import MemorySearchFilters, MemorySearchOptions, MemoryStore

logger = logging.getLogger(__name__)


class SemanticMemorySearch(Protocol):
    """Vector-store search surface (e.g. QdrantMemoryStore) used for retrieval."""

    def search(
        self,
        query: str,
        filters: MemorySearchFilters | None = ...,
        options: MemorySearchOptions | None = ...,
        vector: tuple[float, ...] = ...,
    ) -> tuple[MemoryItem, ...]: ...


class VectorMemoryStore(SemanticMemorySearch, Protocol):
    """Full vector adapter (search + write), e.g. QdrantMemoryStore."""

    def upsert(
        self,
        items: tuple[MemoryItem, ...] | list[MemoryItem],
        embeddings: dict[str, tuple[float, ...]] | None = ...,
    ) -> None: ...

    def ensure_collection(self, dimension: int | None = ..., distance: str = ...) -> None: ...


def hybrid_search(
    query: str,
    *,
    store: MemoryStore,
    embedder: EmbeddingProvider | None = None,
    vector: SemanticMemorySearch | None = None,
    graph: GraphMemoryAdapter | None = None,
    filters: MemorySearchFilters | None = None,
    options: MemorySearchOptions | None = None,
    include_relational: bool = True,
    include_vector: bool = True,
    include_graph: bool = True,
) -> tuple[MemoryItem, ...]:
    """Merge relational, semantic and graph-expanded hits, deduped and capped.

    Order: relational (source of truth) → semantic (Qdrant) → graph neighbours
    (Neo4j). Returns at most ``options.limit`` items.
    """

    filters = filters or MemorySearchFilters()
    options = options or MemorySearchOptions()
    ordered: list[MemoryItem] = []
    seen: set[str] = set()

    def _add(items: Iterable[MemoryItem]) -> None:
        for item in items:
            if item.id not in seen:
                seen.add(item.id)
                ordered.append(item)

    if include_relational:
        _add(store.search(query, filters=filters, options=options))

    if include_vector and vector is not None and embedder is not None:
        try:
            query_vector = embedder.embed([query])[0]
            _add(vector.search(query, filters=filters, options=options, vector=query_vector))
        except Exception as exc:
            logger.warning("vector search failed (%s); skipping semantic hits", exc)

    if include_graph and graph is not None:
        try:
            neighbor_ids = [
                neighbor for item in list(ordered) for neighbor in graph.neighbors(item.id)
            ]
            for neighbor_id in neighbor_ids:
                if neighbor_id in seen:
                    continue
                item = store.get_by_id(neighbor_id)
                if item is not None:
                    _add([item])
        except Exception as exc:
            logger.warning("graph expansion failed (%s); skipping neighbours", exc)

    return tuple(ordered[: options.limit])
