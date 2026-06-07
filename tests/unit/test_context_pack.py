"""Behavior tests for governed context pack construction."""

import pytest
from naf_sdk.coding_agent import TargetAgent
from naf_sdk.contracts import MemoryItem, MemoryItemKind, MemoryScope, MemoryStatus, TrustLevel
from naf_sdk.memory.context_pack import build_context_pack

pytestmark = pytest.mark.unit


def test_context_pack_separates_trusted_external_stale_and_quarantined_context():
    trusted = MemoryItem(
        id="trusted",
        scope=MemoryScope.SYSTEM,
        kind=MemoryItemKind.DECISION,
        title="Trusted",
        content="Use NAF Runtime",
        source="notion",
        trust_level=TrustLevel.VALIDATED_DECISION,
    )
    external = MemoryItem(
        id="external",
        scope=MemoryScope.SYSTEM,
        kind=MemoryItemKind.EXTERNAL,
        title="External",
        content="Blog post",
        source="web",
        trust_level=TrustLevel.UNTRUSTED_EXTERNAL,
    )
    stale = trusted.model_copy(update={"id": "stale", "status": MemoryStatus.STALE})
    quarantined = external.model_copy(update={"id": "bad", "status": MemoryStatus.QUARANTINED})

    pack = build_context_pack(
        mission_id="mission",
        task_id="task",
        objective="Implement graph",
        target_agent=TargetAgent.CODEX,
        allowed_scope=("packages/core/**",),
        retrieved_chunks=(trusted, external, stale, quarantined),
        relevant_files=("packages/core/src/naf_sdk/runtime/graph.py",),
        related_tests=("tests/unit/test_graph.py",),
    )

    assert [item.id for item in pack.trusted_context] == ["trusted"]
    assert [item.id for item in pack.external_references] == ["external"]
    assert pack.stale_context_warnings == ("stale",)
    assert [item.id for item in pack.retrieved_chunks] == ["trusted", "external", "stale"]
