from collections.abc import Mapping

import pytest
from naf_sdk.coding_agent import TargetAgent
from naf_sdk.contracts import (
    AgentScope,
    MemoryItem,
    MemoryItemKind,
    MemoryScope,
    MemoryStatus,
    TrustLevel,
)
from naf_sdk.memory.store import InMemoryMemoryStore
from naf_sdk.skills import SkillExecutionContext
from naf_sdk.skills.context_skill import (
    ContextSkill,
    ContextSkillInput,
    EnvironmentMetadataProvider,
    WorkflowStateProvider,
)


def make_context(tenant_id: str, run_id: str) -> SkillExecutionContext:
    return SkillExecutionContext(
        tenant_id=tenant_id,
        workflow_id="workflow-a",
        run_id=run_id,
        step_id="step-a",
        trace_metadata={"correlation_id": f"corr-{run_id}"},
    )


def make_item(
    item_id: str,
    tenant_id: str,
    content: str,
    *,
    trust: TrustLevel = TrustLevel.TRUSTED_INTERNAL,
    status: MemoryStatus = MemoryStatus.ACTIVE,
    scope: MemoryScope = MemoryScope.TENANT,
    allowed_for_codegen: bool = True,
    allowed_for_decision: bool = True,
    agent_scope: AgentScope = AgentScope.SHARED,
    metadata: dict[str, object] | None = None,
) -> MemoryItem:
    return MemoryItem(
        id=item_id,
        tenant_id=tenant_id,
        repo_id=f"repo-{tenant_id}",
        kind=MemoryItemKind.DOC,
        title=item_id,
        scope=scope,
        content=content,
        source="unit-test",
        agent_scope=agent_scope,
        trust_level=trust,
        status=status,
        allowed_for_codegen=allowed_for_codegen,
        allowed_for_decision=allowed_for_decision,
        metadata=metadata or {},
    )


class FakeWorkflowStateProvider:
    def __init__(self, states: Mapping[tuple[str, str], Mapping[str, object]]) -> None:
        self.states = states

    def get_authorized_state(
        self,
        context: SkillExecutionContext,
        allowed_fields: tuple[str, ...],
    ) -> Mapping[str, object]:
        state = self.states.get((context.tenant_id, context.run_id), {})
        return {key: value for key, value in state.items() if key in allowed_fields}


class FakeEnvironmentProvider:
    def get_metadata(self, context: SkillExecutionContext) -> Mapping[str, object]:
        return {"runtime": "test", "tenant": context.tenant_id}


def make_input(
    *,
    purpose: str = "context",
    target_agent: str = "codex",
    allowed_state_fields: tuple[str, ...] = ("phase",),
) -> ContextSkillInput:
    return ContextSkillInput(
        query="workflow context",
        mission_id="mission-a",
        task_id="task-a",
        objective="Complete the task.",
        target_agent=target_agent,
        allowed_scope=("packages/core/**",),
        allowed_state_fields=allowed_state_fields,
        relevant_files=("packages/core/src/naf_sdk/skills/context_skill.py",),
        related_tests=("tests/unit/test_context_skill.py",),
        forbidden_actions=("Do not access other tenants.",),
        purpose=purpose,
    )


@pytest.mark.asyncio
async def test_context_skill_isolates_tenants_and_runs() -> None:
    store = InMemoryMemoryStore(
        [
            make_item("tenant-a-item", "tenant-a", "workflow context for tenant A"),
            make_item("tenant-b-item", "tenant-b", "workflow context for tenant B"),
            make_item(
                "system-item",
                "default",
                "workflow context system",
                scope=MemoryScope.SYSTEM,
            ),
        ]
    )
    state_provider = FakeWorkflowStateProvider(
        {
            ("tenant-a", "run-a"): {"phase": "draft", "private": "not-allowed"},
            ("tenant-b", "run-b"): {"phase": "review"},
        }
    )
    skill = ContextSkill(store, state_provider, FakeEnvironmentProvider())

    output_a = await skill.execute(make_context("tenant-a", "run-a"), make_input())
    output_b = await skill.execute(make_context("tenant-b", "run-b"), make_input())

    ids_a = {item["id"] for item in output_a.context_pack["retrieved_chunks"]}
    ids_b = {item["id"] for item in output_b.context_pack["retrieved_chunks"]}
    assert ids_a == {"tenant-a-item"}
    assert ids_b == {"tenant-b-item"}
    assert output_a.workflow_state == {"phase": "draft"}
    assert output_b.workflow_state == {"phase": "review"}
    assert output_a.trace_metadata["correlation_id"] == "corr-run-a"
    assert output_b.trace_metadata["correlation_id"] == "corr-run-b"


@pytest.mark.asyncio
async def test_context_skill_reuses_trust_and_freshness_classification() -> None:
    store = InMemoryMemoryStore(
        [
            make_item("trusted", "tenant-a", "workflow context trusted"),
            make_item(
                "external",
                "tenant-a",
                "workflow context external",
                trust=TrustLevel.UNTRUSTED_EXTERNAL,
            ),
            make_item(
                "candidate",
                "tenant-a",
                "workflow context candidate",
                trust=TrustLevel.GENERATED_CANDIDATE,
            ),
            make_item(
                "stale",
                "tenant-a",
                "workflow context stale",
                status=MemoryStatus.STALE,
            ),
            make_item(
                "quarantined",
                "tenant-a",
                "workflow context quarantined",
                status=MemoryStatus.QUARANTINED,
            ),
        ]
    )
    skill = ContextSkill(store, FakeWorkflowStateProvider({}))
    output = await skill.execute(make_context("tenant-a", "run-a"), make_input())

    pack = output.context_pack
    assert {item["id"] for item in pack["trusted_context"]} == {"trusted"}
    assert {item["id"] for item in pack["external_references"]} == {"external"}
    assert pack["stale_context_warnings"] == ["stale"]
    assert "quarantined" not in {item["id"] for item in pack["retrieved_chunks"]}


@pytest.mark.asyncio
async def test_context_skill_enforces_codegen_and_decision_permissions() -> None:
    store = InMemoryMemoryStore(
        [
            make_item("allowed-code", "tenant-a", "workflow context code", allowed_for_codegen=True),
            make_item("denied-code", "tenant-a", "workflow context code", allowed_for_codegen=False),
            make_item(
                "denied-decision",
                "tenant-a",
                "workflow context decision",
                allowed_for_decision=False,
            ),
        ]
    )
    skill = ContextSkill(store, FakeWorkflowStateProvider({}))

    code_output = await skill.execute(
        make_context("tenant-a", "run-code"),
        make_input(purpose="codegen", allowed_state_fields=()),
    )
    decision_output = await skill.execute(
        make_context("tenant-a", "run-decision"),
        make_input(purpose="decision", allowed_state_fields=()),
    )

    code_ids = {item["id"] for item in code_output.context_pack["retrieved_chunks"]}
    decision_ids = {item["id"] for item in decision_output.context_pack["retrieved_chunks"]}
    assert code_ids == {"allowed-code", "denied-decision"}
    assert decision_ids == {"allowed-code", "denied-code"}


@pytest.mark.asyncio
async def test_context_skill_redacts_secret_fields_and_token_patterns() -> None:
    store = InMemoryMemoryStore(
        [
            make_item(
                "sensitive",
                "tenant-a",
                "workflow context with Bearer super-secret-token",
                metadata={"api_key": "do-not-leak", "source": "unit-test"},
            )
        ]
    )
    state_provider = FakeWorkflowStateProvider(
        {("tenant-a", "run-a"): {"phase": "draft", "password": "do-not-leak"}}
    )
    skill = ContextSkill(store, state_provider)
    output = await skill.execute(make_context("tenant-a", "run-a"), make_input())

    retrieved = output.context_pack["retrieved_chunks"][0]
    assert "[REDACTED]" in retrieved["content"]
    assert retrieved["metadata"]["api_key"] == "[REDACTED]"
    assert output.workflow_state["password"] == "[REDACTED]"


@pytest.mark.asyncio
async def test_context_skill_rejects_state_outside_explicit_allowlist() -> None:
    class LeakyProvider:
        def get_authorized_state(
            self,
            context: SkillExecutionContext,
            allowed_fields: tuple[str, ...],
        ) -> Mapping[str, object]:
            return {"phase": "draft", "secret": "must-not-escape"}

    skill = ContextSkill(InMemoryMemoryStore(), LeakyProvider())
    with pytest.raises(ValueError, match="outside the allowlist"):
        await skill.execute(
            make_context("tenant-a", "run-a"),
            make_input(allowed_state_fields=("phase",)),
        )


@pytest.mark.asyncio
async def test_context_skill_rejects_non_json_environment_clients_and_callbacks() -> None:
    class LeakyEnvironment:
        def get_metadata(self, context: SkillExecutionContext) -> Mapping[str, object]:
            return {"callback": lambda: None}

    skill = ContextSkill(InMemoryMemoryStore(), FakeWorkflowStateProvider({}), LeakyEnvironment())
    with pytest.raises(TypeError, match="JSON-compatible"):
        await skill.execute(
            make_context("tenant-a", "run-a"),
            make_input(allowed_state_fields=()),
        )


def test_context_skill_requires_valid_allowlist_fields() -> None:
    with pytest.raises(ValueError, match="sensitive fields"):
        ContextSkillInput(
            query="query",
            mission_id="mission",
            task_id="task",
            objective="objective",
            target_agent="codex",
            allowed_scope=("packages/**",),
            allowed_state_fields=("access_token",),
        )


def test_context_skill_has_no_global_instance() -> None:
    import importlib

    module = importlib.import_module("naf_sdk.skills.context_skill")
    assert not hasattr(module, "context_skill")
