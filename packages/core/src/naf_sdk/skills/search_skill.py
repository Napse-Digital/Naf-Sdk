"""SearchSkill: governed access to relational, vector, graph and external retrieval."""

from __future__ import annotations

from typing import Literal, Protocol

from pydantic import Field, field_validator, model_validator

from naf_sdk.contracts import (
    AgentScope,
    MemoryItem,
    MemoryItemKind,
    MemoryScope,
    MemoryStatus,
    TrustLevel,
)
from naf_sdk.memory.embeddings import EmbeddingProvider
from naf_sdk.memory.search import VectorMemoryStore, hybrid_search
from naf_sdk.memory.services import GraphMemoryAdapter
from naf_sdk.memory.store import (
    MemorySearchFilters,
    MemorySearchOptions,
    MemoryStore,
    is_completed_operational_item,
)
from naf_sdk.skills.context import SkillExecutionContext
from naf_sdk.skills.contracts import Skill, SkillInput, SkillMetadata, SkillOutput
from naf_sdk.skills.execution import (
    SkillDependencyUnavailableError,
    SkillPolicyViolationError,
)

SearchSource = Literal["relational", "vector", "graph", "external"]


class ExternalSearchAuthorizer(Protocol):
    """Explicit egress authorization supplied by the owning policy/connector layer."""

    async def authorize(
        self,
        context: SkillExecutionContext,
        connector_id: str,
        query: str,
    ) -> bool: ...


class ExternalSearchProvider(Protocol):
    """Configured external connector adapter; it must preserve source provenance."""

    async def search(
        self,
        context: SkillExecutionContext,
        connector_id: str,
        query: str,
        filters: MemorySearchFilters,
        options: MemorySearchOptions,
    ) -> tuple[MemoryItem, ...]: ...


class SearchSkillInput(SkillInput):
    """Typed retrieval query; tenant identity is always derived from execution context."""

    query: str = Field(min_length=1)
    sources: tuple[SearchSource, ...] = ("relational",)
    repo_id: str | None = None
    kind: MemoryItemKind | None = None
    agent_scope: AgentScope = AgentScope.SHARED
    module: str | None = None
    source_path: str | None = None
    trust_level: TrustLevel | None = None
    status: MemoryStatus | None = None
    include_stale: bool = False
    include_completed_operational: bool = False
    limit: int = Field(default=10, ge=1, le=100)
    external_connector_id: str | None = Field(default=None, min_length=1)

    @field_validator("sources")
    @classmethod
    def validate_sources(cls, value: tuple[SearchSource, ...]) -> tuple[SearchSource, ...]:
        if not value:
            raise ValueError("At least one search source must be selected.")
        if len(set(value)) != len(value):
            raise ValueError("Search sources must be unique.")
        return value

    @model_validator(mode="after")
    def validate_source_dependencies(self) -> SearchSkillInput:
        if "graph" in self.sources and not {"relational", "vector"}.intersection(self.sources):
            raise ValueError("Graph expansion requires relational or vector seed results.")
        if "external" in self.sources and self.external_connector_id is None:
            raise ValueError("External search requires an explicit connector id.")
        if "external" not in self.sources and self.external_connector_id is not None:
            raise ValueError("external_connector_id is only valid when external is selected.")
        if self.status == MemoryStatus.QUARANTINED:
            raise ValueError("SearchSkill never returns quarantined memory.")
        if self.status in {MemoryStatus.STALE, MemoryStatus.DEPRECATED} and not self.include_stale:
            raise ValueError("Stale status filters require include_stale=true.")
        return self


class SearchSkillOutput(SkillOutput):
    """Memory hits preserve their original provenance, trust and freshness metadata."""

    items: tuple[MemoryItem, ...] = ()
    sources_requested: tuple[SearchSource, ...] = ()


def _matches_external_filters(
    item: MemoryItem,
    context: SkillExecutionContext,
    payload: SearchSkillInput,
) -> bool:
    """Apply tenant and common MemoryStore visibility rules to connector results."""

    if item.tenant_id != context.tenant_id or item.scope != MemoryScope.TENANT:
        raise SkillPolicyViolationError("search_tenant_isolation", "external_result_out_of_scope")
    if item.trust_level != TrustLevel.UNTRUSTED_EXTERNAL:
        raise SkillPolicyViolationError("search_provenance", "external_result_trust_mismatch")
    excluded = (
        item.status == MemoryStatus.QUARANTINED,
        not payload.include_stale and item.status in {MemoryStatus.STALE, MemoryStatus.DEPRECATED},
        not payload.include_completed_operational and is_completed_operational_item(item),
        payload.repo_id is not None and item.repo_id != payload.repo_id,
        payload.kind is not None and item.kind != payload.kind,
        item.agent_scope not in {payload.agent_scope, AgentScope.SHARED},
        payload.module is not None and item.module != payload.module,
        payload.source_path is not None and item.source_path != payload.source_path,
        payload.trust_level is not None and item.trust_level != payload.trust_level,
        payload.status is not None and item.status != payload.status,
    )
    return not any(excluded)


class SearchSkill(Skill[SearchSkillInput, SearchSkillOutput]):
    """Run selected NAF Memory retrieval paths and explicitly authorized external search."""

    input_schema = SearchSkillInput
    output_schema = SearchSkillOutput

    def __init__(
        self,
        memory_store: MemoryStore,
        *,
        embedder: EmbeddingProvider | None = None,
        vector_store: VectorMemoryStore | None = None,
        graph_store: GraphMemoryAdapter | None = None,
        external_provider: ExternalSearchProvider | None = None,
        external_authorizer: ExternalSearchAuthorizer | None = None,
    ) -> None:
        if memory_store is None:
            raise TypeError("SearchSkill requires the canonical NAF MemoryStore.")
        if (embedder is None) != (vector_store is None):
            raise ValueError("embedder and vector_store must be injected together.")
        if (external_provider is None) != (external_authorizer is None):
            raise ValueError("External search requires both a provider and an authorizer.")
        super().__init__(
            SkillMetadata(
                id="search",
                version="1.0.0",
                name="Search",
                description="Searches tenant-scoped NAF Memory with governed external retrieval.",
                capabilities=("memory.search", "memory.search.external"),
            )
        )
        self._memory_store = memory_store
        self._embedder = embedder
        self._vector_store = vector_store
        self._graph_store = graph_store
        self._external_provider = external_provider
        self._external_authorizer = external_authorizer

    def _validate_dependencies(self, selected: set[SearchSource]) -> None:
        if "vector" in selected and (self._embedder is None or self._vector_store is None):
            raise SkillDependencyUnavailableError("vector-memory-search")
        if "graph" in selected and self._graph_store is None:
            raise SkillDependencyUnavailableError("graph-memory-search")

    def _search_internal(
        self,
        payload: SearchSkillInput,
        filters: MemorySearchFilters,
        options: MemorySearchOptions,
        selected: set[SearchSource],
    ) -> tuple[MemoryItem, ...]:
        if not selected.intersection({"relational", "vector", "graph"}):
            return ()
        return hybrid_search(
            payload.query,
            store=self._memory_store,
            embedder=self._embedder if "vector" in selected else None,
            vector=self._vector_store if "vector" in selected else None,
            graph=self._graph_store if "graph" in selected else None,
            filters=filters,
            options=options,
            include_relational="relational" in selected,
            include_vector="vector" in selected,
            include_graph="graph" in selected,
        )

    async def _search_external(
        self,
        context: SkillExecutionContext,
        payload: SearchSkillInput,
        filters: MemorySearchFilters,
        options: MemorySearchOptions,
    ) -> tuple[MemoryItem, ...]:
        if self._external_provider is None or self._external_authorizer is None:
            raise SkillDependencyUnavailableError("external-search-connector")
        connector_id = payload.external_connector_id
        if connector_id is None:
            raise ValueError("External search requires an explicit connector id.")
        authorized = await self._external_authorizer.authorize(
            context,
            connector_id,
            payload.query,
        )
        if not authorized:
            raise SkillPolicyViolationError(
                "external_egress", "search_connector_not_authorized"
            )
        items = await self._external_provider.search(
            context,
            connector_id,
            payload.query,
            filters,
            options,
        )
        return tuple(
            item for item in items if _matches_external_filters(item, context, payload)
        )

    async def execute(
        self,
        context: SkillExecutionContext,
        payload: SearchSkillInput,
    ) -> SearchSkillOutput:
        selected = set(payload.sources)
        self._validate_dependencies(selected)
        filters = MemorySearchFilters(
            tenant_id=context.tenant_id,
            repo_id=payload.repo_id,
            kind=payload.kind,
            agent_scope=payload.agent_scope,
            module=payload.module,
            source_path=payload.source_path,
            trust_level=payload.trust_level,
            status=payload.status,
        )
        options = MemorySearchOptions(
            limit=payload.limit,
            include_stale=payload.include_stale,
            include_quarantined=False,
            include_completed_operational=payload.include_completed_operational,
        )
        internal_items = self._search_internal(payload, filters, options, selected)
        results = [
            item
            for item in internal_items
            if item.tenant_id == context.tenant_id and item.scope == MemoryScope.TENANT
        ]
        seen = {item.id for item in results}
        if "external" in selected:
            external_items = await self._search_external(context, payload, filters, options)
            for item in external_items:
                if item.id not in seen:
                    seen.add(item.id)
                    results.append(item)
        return SearchSkillOutput(
            items=tuple(results[: payload.limit]),
            sources_requested=payload.sources,
        )
