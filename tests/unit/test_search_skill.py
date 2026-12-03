"""Behavior and policy tests for the Search SDK Skill."""

from __future__ import annotations

import pytest
from naf_sdk.contracts import (
    AgentScope,
    MemoryItem,
    MemoryItemKind,
    MemoryScope,
    MemoryStatus,
    TrustLevel,
)
from naf_sdk.memory.embeddings import DeterministicEmbeddingProvider
from naf_sdk.memory.services import InMemoryGraphMemoryAdapter
from naf_sdk.memory.store import InMemoryMemoryStore
from naf_sdk.skills import (
    SearchSkill,
    SearchSkillInput,
    SkillDependencyUnavailableError,
    SkillExecutionContext,
    SkillPolicyViolationError,
)
from pydantic import ValidationError


def _context(tenant_id: str = "tenant-a") -> SkillExecutionContext:
    return SkillExecutionContext(
        tenant_id=tenant_id,
        workflow_id="workflow-a",
        run_id="run-a",
        step_id="search",
    )


def _item(
    item_id: str,
    tenant_id: str,
    content: str,
    *,
    trust: TrustLevel = TrustLevel.TRUSTED_INTERNAL,
    status: MemoryStatus = MemoryStatus.ACTIVE,
    source: str = "memory",
) -> MemoryItem:
    return MemoryItem(
        id=item_id,
        tenant_id=tenant_id,
        repo_id="repo-a",
        kind=MemoryItemKind.DOC,
        title=item_id,
        scope=MemoryScope.TENANT,
        content=content,
        summary=content,
        source=source,
        source_url="https://example.test/source" if source == "external" else None,
        agent_scope=AgentScope.SHARED,
        trust_level=trust,
        status=status,
    )


class StubVector:
    def __init__(self, items: tuple[MemoryItem, ...]) -> None:
        self.items = items
        self.calls = 0

    def search(self, query, filters=None, options=None, vector=(0.0,)):
        self.calls += 1
        return self.items

    def upsert(self, items, embeddings=None) -> None:
        return None

    def ensure_collection(self, dimension=None, distance="Cosine") -> None:
        return None


class AllowExternal:
    def __init__(self, allowed: bool = True) -> None:
        self.allowed = allowed
        self.calls: list[tuple[str, str]] = []

    async def authorize(self, context, connector_id: str, query: str) -> bool:
        self.calls.append((connector_id, query))
        return self.allowed


class StubExternal:
    def __init__(self, items: tuple[MemoryItem, ...]) -> None:
        self.items = items
        self.calls = 0

    async def search(self, context, connector_id, query, filters, options):
        self.calls += 1
        return self.items


@pytest.mark.asyncio
async def test_search_skill_uses_tenant_scoped_relational_results() -> None:
    store = InMemoryMemoryStore(
        (
            _item("a", "tenant-a", "local first architecture"),
            _item("b", "tenant-b", "local first architecture"),
        )
    )
    skill = SearchSkill(store)
    result = await skill.execute(
        _context(),
        SearchSkillInput(query="local first", sources=("relational",)),
    )

    assert [item.id for item in result.items] == ["a"]
    assert result.sources_requested == ("relational",)


@pytest.mark.asyncio
async def test_search_skill_selects_vector_and_graph_sources_through_hybrid_search() -> None:
    vector_item = _item("vector", "tenant-a", "semantic result")
    neighbor = _item("neighbor", "tenant-a", "graph expanded result")
    store = InMemoryMemoryStore((neighbor,))
    vector = StubVector((vector_item,))
    graph = InMemoryGraphMemoryAdapter()
    graph.link("vector", "related_to", "neighbor")
    skill = SearchSkill(
        store,
        embedder=DeterministicEmbeddingProvider(16),
        vector_store=vector,
        graph_store=graph,
    )

    result = await skill.execute(
        _context(),
        SearchSkillInput(query="semantic", sources=("vector", "graph")),
    )

    assert [item.id for item in result.items] == ["vector", "neighbor"]
    assert vector.calls == 1


@pytest.mark.asyncio
async def test_search_skill_applies_freshness_and_trust_filters() -> None:
    store = InMemoryMemoryStore(
        (
            _item("active", "tenant-a", "policy source"),
            _item("stale", "tenant-a", "policy source", status=MemoryStatus.STALE),
            _item(
                "untrusted",
                "tenant-a",
                "policy source",
                trust=TrustLevel.UNTRUSTED_EXTERNAL,
            ),
        )
    )
    skill = SearchSkill(store)
    active = await skill.execute(
        _context(),
        SearchSkillInput(query="policy", trust_level=TrustLevel.TRUSTED_INTERNAL),
    )
    stale = await skill.execute(
        _context(),
        SearchSkillInput(
            query="policy",
            trust_level=TrustLevel.TRUSTED_INTERNAL,
            include_stale=True,
        ),
    )

    assert [item.id for item in active.items] == ["active"]
    assert {item.id for item in stale.items} == {"active", "stale"}


@pytest.mark.asyncio
async def test_search_skill_requires_selected_vector_and_graph_dependencies() -> None:
    skill = SearchSkill(InMemoryMemoryStore())
    with pytest.raises(SkillDependencyUnavailableError):
        await skill.execute(_context(), SearchSkillInput(query="query", sources=("vector",)))
    with pytest.raises(SkillDependencyUnavailableError):
        await skill.execute(
            _context(), SearchSkillInput(query="query", sources=("relational", "graph"))
        )


@pytest.mark.asyncio
async def test_external_search_requires_explicit_authorization_before_provider_call() -> None:
    authorizer = AllowExternal(allowed=False)
    provider = StubExternal(
        (
            _item(
                "external",
                "tenant-a",
                "external result",
                trust=TrustLevel.UNTRUSTED_EXTERNAL,
                source="external",
            ),
        )
    )
    skill = SearchSkill(
        InMemoryMemoryStore(),
        external_provider=provider,
        external_authorizer=authorizer,
    )

    with pytest.raises(SkillPolicyViolationError):
        await skill.execute(
            _context(),
            SearchSkillInput(
                query="external",
                sources=("external",),
                external_connector_id="connector-a",
            ),
        )

    assert authorizer.calls == [("connector-a", "external")]
    assert provider.calls == 0


@pytest.mark.asyncio
async def test_external_search_preserves_untrusted_provenance_and_tenant_scope() -> None:
    external = _item(
        "external",
        "tenant-a",
        "external reference",
        trust=TrustLevel.UNTRUSTED_EXTERNAL,
        source="external",
    )
    authorizer = AllowExternal()
    provider = StubExternal((external,))
    skill = SearchSkill(
        InMemoryMemoryStore(),
        external_provider=provider,
        external_authorizer=authorizer,
    )

    result = await skill.execute(
        _context(),
        SearchSkillInput(
            query="reference",
            sources=("external",),
            external_connector_id="connector-a",
        ),
    )

    assert result.items == (external,)
    assert result.items[0].trust_level == TrustLevel.UNTRUSTED_EXTERNAL
    assert result.items[0].source_url is not None


@pytest.mark.asyncio
async def test_external_search_rejects_cross_tenant_or_trust_escalated_results() -> None:
    wrong_tenant = _item(
        "wrong-tenant",
        "tenant-b",
        "external",
        trust=TrustLevel.UNTRUSTED_EXTERNAL,
        source="external",
    )
    authorizer = AllowExternal()
    provider = StubExternal((wrong_tenant,))
    skill = SearchSkill(
        InMemoryMemoryStore(),
        external_provider=provider,
        external_authorizer=authorizer,
    )

    with pytest.raises(SkillPolicyViolationError):
        await skill.execute(
            _context(),
            SearchSkillInput(
                query="external",
                sources=("external",),
                external_connector_id="connector-a",
            ),
        )


def test_search_input_rejects_ambiguous_or_unprotected_source_selection() -> None:
    with pytest.raises(ValidationError):
        SearchSkillInput(query="x", sources=())
    with pytest.raises(ValidationError):
        SearchSkillInput(query="x", sources=("graph",))
    with pytest.raises(ValidationError):
        SearchSkillInput(query="x", sources=("external",))
    with pytest.raises(ValidationError):
        SearchSkillInput(query="x", sources=("relational",), external_connector_id="connector-a")
    with pytest.raises(ValidationError):
        SearchSkillInput(query="x", status=MemoryStatus.QUARANTINED)
