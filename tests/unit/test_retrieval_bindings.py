"""Injected runtime resolution tests for logical retrieval ids."""

import pytest
from naf_sdk.contracts import GraphExpansionConfig, RetrievalConfig, RetrievalRerankConfig, RetrievalStrategy
from naf_sdk.memory.embeddings import DeterministicEmbeddingProvider
from naf_sdk.memory.search import (
    RetrievalBindingUnavailableError,
    RetrievalRuntimeResolver,
    SemanticMemorySearch,
    resolve_retrieval_bindings,
)
from naf_sdk.memory.services import GraphMemoryAdapter, InMemoryGraphMemoryAdapter
from naf_sdk.memory.store import MemorySearchFilters, MemorySearchOptions
from naf_sdk.contracts import MemoryItem

pytestmark = pytest.mark.unit


class FakeVectorSource:
    def search(
        self,
        query: str,
        filters: MemorySearchFilters | None = None,
        options: MemorySearchOptions | None = None,
        vector: tuple[float, ...] = (),
    ) -> tuple[MemoryItem, ...]:
        return ()


class FakeReranker:
    def rerank(
        self,
        query: str,
        items: tuple[MemoryItem, ...],
        *,
        limit: int,
    ) -> tuple[MemoryItem, ...]:
        return items[:limit]


class FakeResolver:
    def __init__(self) -> None:
        self.vector = FakeVectorSource()
        self.embedder = DeterministicEmbeddingProvider()
        self.graph = InMemoryGraphMemoryAdapter()
        self.reranker = FakeReranker()

    def resolve_vector_source(self, source_id: str) -> SemanticMemorySearch | None:
        return self.vector if source_id == "qdrant-primary" else None

    def resolve_embedding_provider(self, model_id: str):
        return self.embedder if model_id == "embedding-default" else None

    def resolve_graph_adapter(self, source_id: str) -> GraphMemoryAdapter | None:
        return self.graph if source_id == "neo4j-primary" else None

    def resolve_reranker(self, reranker_id: str):
        return self.reranker if reranker_id == "cross-encoder-default" else None


def test_logical_retrieval_ids_resolve_only_through_injected_runtime() -> None:
    resolver = FakeResolver()
    config = RetrievalConfig(
        strategy=RetrievalStrategy.HYBRID_GRAPH,
        vector_source_ids=("qdrant-primary",),
        embedding_model_id="embedding-default",
        graph=GraphExpansionConfig(enabled=True, source_id="neo4j-primary"),
        rerank=RetrievalRerankConfig(
            reranker_id="cross-encoder-default",
            candidate_limit=20,
        ),
    )

    bindings = resolve_retrieval_bindings(config, resolver=resolver)

    assert bindings.vector_sources == (resolver.vector,)
    assert bindings.embedder is resolver.embedder
    assert bindings.graph is resolver.graph
    assert bindings.reranker is resolver.reranker


def test_missing_logical_binding_fails_before_workflow_compilation() -> None:
    resolver: RetrievalRuntimeResolver = FakeResolver()
    config = RetrievalConfig(
        strategy=RetrievalStrategy.VECTOR,
        vector_source_ids=("qdrant-unregistered",),
        embedding_model_id="embedding-default",
    )

    with pytest.raises(RetrievalBindingUnavailableError) as error:
        resolve_retrieval_bindings(config, resolver=resolver)

    assert error.value.binding_kind == "vector source"
    assert error.value.logical_id == "qdrant-unregistered"


def test_relational_retrieval_needs_no_vector_or_graph_runtime_bindings() -> None:
    bindings = resolve_retrieval_bindings(RetrievalConfig(), resolver=FakeResolver())

    assert bindings.vector_sources == ()
    assert bindings.embedder is None
    assert bindings.graph is None
    assert bindings.reranker is None
