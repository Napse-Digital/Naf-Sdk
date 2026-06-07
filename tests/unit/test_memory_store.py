"""Behavior tests for local memory stores and active-cache validation."""

from datetime import UTC, datetime

import pytest
from naf_sdk.contracts import AgentScope, MemoryItem, MemoryItemKind, MemoryScope, MemoryStatus
from naf_sdk.memory.store import (
    InMemoryMemoryStore,
    MemoryManifest,
    MemorySearchFilters,
    MemorySearchOptions,
    validate_active_memory_cache,
)

pytestmark = pytest.mark.unit


def _item(item_id: str, content: str, kind: MemoryItemKind = MemoryItemKind.DOC) -> MemoryItem:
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
        source_path=f".napse/{item_id}.md",
        agent_scope=AgentScope.CODEX,
        status=MemoryStatus.ACTIVE,
        created_at=datetime(2026, 6, 7, tzinfo=UTC),
        updated_at=datetime(2026, 6, 7, tzinfo=UTC),
    )


def test_in_memory_store_search_filters_trust_status_and_agent_scope():
    store = InMemoryMemoryStore()
    store.upsert([_item("mem_graphify", "Graphify maps repository context")])
    store.upsert([_item("mem_claude", "Frontend page")])
    store.mark_stale(["mem_claude"])

    results = store.search(
        "Graphify",
        filters=MemorySearchFilters(
            tenant_id="napse",
            repo_id="naf-sdk",
            agent_scope=AgentScope.CODEX,
            status=MemoryStatus.ACTIVE,
        ),
        options=MemorySearchOptions(limit=5),
    )

    assert [item.id for item in results] == ["mem_graphify"]


def test_validate_active_memory_cache_deletes_completed_missions_and_tasks():
    store = InMemoryMemoryStore()
    completed = _item("mission_done", "done", MemoryItemKind.MISSION).model_copy(
        update={"metadata": {"lifecycle_status": "done"}}
    )
    episode = _item("episode_done", "summary", MemoryItemKind.EPISODE)
    store.upsert([completed, episode])

    report = validate_active_memory_cache(store)

    assert report.deleted_ids == ("mission_done",)
    assert store.get_by_id("mission_done") is None
    assert store.get_by_id("episode_done") == episode


def test_changed_only_manifest_returns_unseen_or_changed_sources():
    store = InMemoryMemoryStore([_item("mem_a", "content")])
    manifest = MemoryManifest(source_hashes={".napse/mem_a.md": "old"})

    changed = store.changed_only(manifest)

    assert [item.id for item in changed] == ["mem_a"]
