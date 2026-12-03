"""Hybrid retrieval over NAF Memory: relational + vector + graph.

Postgres (the relational ``MemoryStore``) stays the source of truth and is
ranked first; Qdrant adds semantic neighbours; Neo4j (the graph adapter) expands
one hop from the current hits. Each source is best-effort: if a remote store is
unavailable the others still return results.
"""

from __future__ import annotations

import logging
from collections.abc import Iterable
from dataclasses import dataclass
from typing import Protocol

from naf_sdk.contracts import MemoryItem, RetrievalConfig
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


class RetrievalReranker(Protocol):
    """Injected reranking adapter referenced by logical id in WorkflowDefinition."""

    def rerank(
        self,
        query: str,
        items: tuple[MemoryItem, ...],
        *,
        limit: int,
    ) -> tuple[MemoryItem, ...]: ...


class VectorMemoryStore(SemanticMemorySearch, Protocol):
    """Full vector adapter (search + write), e.g. QdrantMemoryStore."""

    def upsert(
        self,
        items: tuple[MemoryItem, ...] | list[MemoryItem],
        embeddings: dict[str, tuple[float, ...]] | None = ...,
    ) -> None: ...

    def ensure_collection(self, dimension: int | None = ..., distance: str = ...) -> None: ...


class RetrievalRuntimeResolver(Protocol):
    """Resolve logical workflow ids to adapters supplied by the active runtime."""

    def resolve_vector_source(self, source_id: str) -> SemanticMemorySearch | None: ...

    def resolve_embedding_provider(self, model_id: str) -> EmbeddingProvider | None: ...

    def resolve_graph_adapter(self, source_id: str) -> GraphMemoryAdapter | None: ...

    def resolve_reranker(self, reranker_id: str) -> RetrievalReranker | None: ...


@dataclass(frozen=True, slots=True)
class ResolvedRetrievalBindings:
    """Runtime-only adapters; this object is never serialized into a workflow contract."""

    vector_sources: tuple[SemanticMemorySearch, ...] = ()
    embedder: EmbeddingProvider | None = None
    graph: GraphMemoryAdapter | None = None
    reranker: RetrievalReranker | None = None


class RetrievalBindingUnavailableError(RuntimeError):
    """Raised when a logical retrieval id cannot be resolved by runtime injection."""

    def __init__(self, binding_kind: str, logical_id: str) -> None:
        self.binding_kind = binding_kind
        self.logical_id = logical_id
        super().__init__(f"No runtime {binding_kind} is registered for logical id {logical_id!r}.")


def resolve_retrieval_bindings(
    config: RetrievalConfig,
    *,
    resolver: RetrievalRuntimeResolver,
) -> ResolvedRetrievalBindings:
    """Resolve every logical id through injected runtime bindings, never from workflow data."""

    vector_sources: list[SemanticMemorySearch] = []
    for source_id in config.vector_source_ids:
        source = resolver.resolve_vector_source(source_id)
        if source is None:
            raise RetrievalBindingUnavailableError("vector source", source_id)
        vector_sources.append(source)

    embedder = None
    if config.embedding_model_id is not None:
        embedder = resolver.resolve_embedding_provider(config.embedding_model_id)
        if embedder is None:
            raise RetrievalBindingUnavailableError("embedding model", config.embedding_model_id)

    graph = None
    if config.graph.enabled and config.graph.source_id is not None:
        graph = resolver.resolve_graph_adapter(config.graph.source_id)
        if graph is None:
            raise RetrievalBindingUnavailableError("graph source", config.graph.source_id)

    reranker = None
    if config.rerank is not None:
        reranker = resolver.resolve_reranker(config.rerank.reranker_id)
        if reranker is None:
            raise RetrievalBindingUnavailableError("reranker", config.rerank.reranker_id)

    return ResolvedRetrievalBindings(
        vector_sources=tuple(vector_sources),
        embedder=embedder,
        graph=graph,
        reranker=reranker,
    )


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
