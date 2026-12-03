"""Typed retrieval configuration and runtime binding tests for F4.3."""

import pytest
from naf_sdk.contracts import (
    GraphExpansionConfig,
    RetrievalConfig,
    RetrievalFilters,
    RetrievalMetadataFilter,
    RetrievalRerankConfig,
    RetrievalStrategy,
    WorkflowDefinition,
    WorkflowPattern,
)
from pydantic import ValidationError

pytestmark = pytest.mark.unit


def test_workflow_definition_remains_compatible_without_retrieval() -> None:
    workflow = WorkflowDefinition(
        id="wf_legacy",
        name="Legacy workflow",
        pattern=WorkflowPattern.CLASSIFY_AND_ACT,
    )

    assert workflow.retrieval is None


def test_workflow_retrieval_config_is_typed_versioned_and_uses_logical_ids() -> None:
    config = RetrievalConfig(
        version="1.2.0",
        strategy=RetrievalStrategy.HYBRID_GRAPH,
        vector_source_ids=("qdrant-primary", "qdrant-archive"),
        embedding_model_id="embedding-default",
        top_k=12,
        min_relevance=0.72,
        filters=RetrievalFilters(
            repo_id="napse-sdk",
            module="memory",
            metadata=(RetrievalMetadataFilter(key="visibility", value="internal"),),
        ),
        graph=GraphExpansionConfig(
            enabled=True,
            source_id="neo4j-primary",
            max_depth=2,
            max_neighbors=30,
        ),
        rerank=RetrievalRerankConfig(reranker_id="cross-encoder-default", candidate_limit=40),
    )

    assert config.strategy is RetrievalStrategy.HYBRID_GRAPH
    assert config.vector_source_ids == ("qdrant-primary", "qdrant-archive")
    assert config.graph.source_id == "neo4j-primary"
    assert config.rerank is not None
    assert "api_key" not in str(config.model_dump()).casefold()
    assert "url" not in config.model_dump()


def test_retrieval_config_rejects_tenant_trust_and_freshness_overrides() -> None:
    with pytest.raises(ValidationError):
        RetrievalFilters.model_validate({"tenant_id": "tenant-attacker"})
    with pytest.raises(ValidationError):
        RetrievalFilters.model_validate({"trust_level": "trusted_internal"})
    with pytest.raises(ValidationError):
        RetrievalFilters.model_validate({"freshness": "include_stale"})
    with pytest.raises(ValidationError):
        RetrievalMetadataFilter(key="tenant_id", value="tenant-attacker")
    with pytest.raises(ValidationError):
        RetrievalMetadataFilter(key="trust_level", value="trusted_internal")
    with pytest.raises(ValidationError):
        RetrievalConfig.model_validate(
            {
                "strategy": "relational",
                "tenant_id": "tenant-attacker",
            }
        )


def test_vector_strategies_require_logical_source_and_embedding_bindings() -> None:
    with pytest.raises(ValidationError):
        RetrievalConfig(strategy=RetrievalStrategy.VECTOR)
    with pytest.raises(ValidationError):
        RetrievalConfig(
            strategy=RetrievalStrategy.VECTOR,
            vector_source_ids=("qdrant-primary",),
        )
    with pytest.raises(ValidationError):
        RetrievalConfig(
            strategy=RetrievalStrategy.RELATIONAL,
            vector_source_ids=("qdrant-primary",),
            embedding_model_id="embedding-default",
        )


def test_graph_and_rerank_limits_are_validated_before_compilation() -> None:
    with pytest.raises(ValidationError):
        RetrievalConfig(
            strategy=RetrievalStrategy.HYBRID_GRAPH,
            vector_source_ids=("qdrant-primary",),
            embedding_model_id="embedding-default",
        )
    with pytest.raises(ValidationError):
        RetrievalConfig(
            strategy=RetrievalStrategy.HYBRID,
            vector_source_ids=("qdrant-primary",),
            embedding_model_id="embedding-default",
            graph=GraphExpansionConfig(enabled=True, source_id="neo4j-primary"),
        )
    with pytest.raises(ValidationError):
        RetrievalConfig(
            strategy=RetrievalStrategy.HYBRID,
            vector_source_ids=("qdrant-primary",),
            embedding_model_id="embedding-default",
            top_k=20,
            rerank=RetrievalRerankConfig(reranker_id="cross-encoder", candidate_limit=10),
        )


def test_retrieval_config_rejects_duplicate_or_invalid_logical_ids_and_versions() -> None:
    with pytest.raises(ValidationError):
        RetrievalConfig(
            strategy=RetrievalStrategy.VECTOR,
            vector_source_ids=("qdrant-primary", "qdrant-primary"),
            embedding_model_id="embedding-default",
        )
    with pytest.raises(ValidationError):
        RetrievalConfig(
            strategy=RetrievalStrategy.VECTOR,
            vector_source_ids=("https://qdrant.example",),
            embedding_model_id="embedding-default",
        )
    with pytest.raises(ValidationError):
        RetrievalConfig(version="1.2")
