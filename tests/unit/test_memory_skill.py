"""Contract and isolation tests for the Memory SDK Skill."""

from __future__ import annotations

from datetime import UTC, datetime

import pytest
from langgraph.checkpoint.memory import InMemorySaver
from naf_sdk.contracts import AgentScope, MemoryItem, MemoryItemKind, MemoryScope, TrustLevel
from naf_sdk.memory.store import InMemoryMemoryStore
from naf_sdk.skills import MemorySkill, MemorySkillInput, SkillExecutionContext
from pydantic import ValidationError


def _context(
    tenant_id: str = "tenant-a",
    *,
    run_id: str = "run-a",
    session_id: str = "session-a",
) -> SkillExecutionContext:
    return SkillExecutionContext(
        tenant_id=tenant_id,
        workflow_id="workflow-a",
        run_id=run_id,
        step_id="memory",
        session_id=session_id,
        trace_metadata={"correlation_id": "memory-test"},
    )


def _item(item_id: str, tenant_id: str, content: str) -> MemoryItem:
    return MemoryItem(
        id=item_id,
        tenant_id=tenant_id,
        repo_id="repo-a",
        kind=MemoryItemKind.EPISODE,
        title=item_id,
        scope=MemoryScope.TENANT,
        content=content,
        summary=content,
        source="test",
        agent_scope=AgentScope.SHARED,
        trust_level=TrustLevel.TRUSTED_INTERNAL,
    )


def _checkpoint(checkpoint_id: str = "checkpoint-a") -> dict[str, object]:
    return {
        "v": 1,
        "id": checkpoint_id,
        "ts": datetime.now(UTC).isoformat(),
        "channel_values": {"messages": [{"type": "human", "content": "hello"}]},
        "channel_versions": {"messages": "1"},
        "versions_seen": {},
        "pending_sends": [],
    }


@pytest.mark.asyncio
async def test_memory_skill_remembers_with_tenant_identity_and_untrusted_defaults() -> None:
    store = InMemoryMemoryStore()
    skill = MemorySkill(store, InMemorySaver())
    result = await skill.execute(
        _context(),
        MemorySkillInput(
            action="remember",
            memory_key="decision-001",
            content="Prefer local-first execution.",
            source="workflow",
        ),
    )

    assert result.memory_item is not None
    assert result.memory_item.tenant_id == "tenant-a"
    assert result.memory_item.scope == MemoryScope.TENANT
    assert result.memory_item.trust_level == TrustLevel.GENERATED_CANDIDATE
    assert result.memory_item.allowed_for_codegen is False
    assert result.memory_item.allowed_for_decision is False
    assert store.get_by_id(result.memory_item.id) == result.memory_item


@pytest.mark.asyncio
async def test_memory_skill_uses_tenant_and_agent_scope_for_recall() -> None:
    store = InMemoryMemoryStore(
        (
            _item("tenant-a-item", "tenant-a", "local-first agent execution"),
            _item("tenant-b-item", "tenant-b", "local-first agent execution"),
        )
    )
    skill = MemorySkill(store, InMemorySaver())
    result = await skill.execute(
        _context(),
        MemorySkillInput(action="recall", query="local-first", agent_scope=AgentScope.SHARED),
    )

    assert [item.id for item in result.memory_items] == ["tenant-a-item"]


@pytest.mark.asyncio
async def test_generated_memory_is_not_recalled_for_codegen_or_decision() -> None:
    store = InMemoryMemoryStore()
    skill = MemorySkill(store, InMemorySaver())
    await skill.execute(
        _context(),
        MemorySkillInput(
            action="remember",
            memory_key="candidate",
            content="Unreviewed generated memory.",
            source="agent",
        ),
    )

    codegen = await skill.execute(
        _context(),
        MemorySkillInput(action="recall", query="generated", purpose="codegen"),
    )
    decision = await skill.execute(
        _context(),
        MemorySkillInput(action="recall", query="generated", purpose="decision"),
    )
    assert codegen.memory_items == ()
    assert decision.memory_items == ()


@pytest.mark.asyncio
async def test_checkpoint_is_saved_and_resumed_across_runs_in_same_session() -> None:
    saver = InMemorySaver()
    skill = MemorySkill(InMemoryMemoryStore(), saver)
    saved = await skill.execute(
        _context(run_id="run-a"),
        MemorySkillInput(action="checkpoint_save", checkpoint=_checkpoint()),
    )
    assert saved.checkpoint_found is True
    assert saved.checkpoint_ref is not None

    resumed = await skill.execute(
        _context(run_id="run-b"),
        MemorySkillInput(action="checkpoint_load"),
    )
    assert resumed.checkpoint_found is True
    assert resumed.checkpoint_ref == saved.checkpoint_ref


@pytest.mark.asyncio
async def test_checkpoint_isolation_between_tenants_and_sessions() -> None:
    skill = MemorySkill(InMemoryMemoryStore(), InMemorySaver())
    await skill.execute(
        _context("tenant-a", session_id="shared-session"),
        MemorySkillInput(action="checkpoint_save", checkpoint=_checkpoint()),
    )

    other_tenant = await skill.execute(
        _context("tenant-b", session_id="shared-session"),
        MemorySkillInput(action="checkpoint_load"),
    )
    other_session = await skill.execute(
        _context("tenant-a", session_id="other-session"),
        MemorySkillInput(action="checkpoint_load"),
    )
    assert other_tenant.checkpoint_found is False
    assert other_session.checkpoint_found is False


@pytest.mark.asyncio
async def test_checkpoint_can_load_an_exact_checkpoint_id() -> None:
    saver = InMemorySaver()
    skill = MemorySkill(InMemoryMemoryStore(), saver)
    saved = await skill.execute(
        _context(),
        MemorySkillInput(action="checkpoint_save", checkpoint=_checkpoint()),
    )
    assert saved.checkpoint_ref is not None

    loaded = await skill.execute(
        _context(),
        MemorySkillInput(
            action="checkpoint_load",
            checkpoint_id=saved.checkpoint_ref["checkpoint_id"],
        ),
    )
    assert loaded.checkpoint_ref == saved.checkpoint_ref


def test_memory_skill_input_requires_action_specific_fields() -> None:
    with pytest.raises(ValidationError):
        MemorySkillInput(action="remember")
    with pytest.raises(ValidationError):
        MemorySkillInput(action="recall")
    with pytest.raises(ValidationError):
        MemorySkillInput(action="checkpoint_save")


def test_memory_skill_rejects_mismatched_checkpoint_fields() -> None:
    with pytest.raises(ValidationError):
        MemorySkillInput(
            action="recall",
            query="memory",
            checkpoint=_checkpoint(),
        )
