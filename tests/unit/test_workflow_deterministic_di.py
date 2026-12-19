"""Test-first deterministic dependency injection and six-pattern E2E matrix."""

from __future__ import annotations

import asyncio
from datetime import UTC, datetime, timedelta

import pytest
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import RetryPolicy
from naf_sdk.contracts import EventType, WorkflowPattern, WorkflowRunStatus
from naf_sdk.memory.search import resolve_retrieval_bindings
from naf_sdk.runtime import WorkflowCompilationError
from naf_sdk.skills import (
    Skill,
    SkillErrorCode,
    SkillExecutionContext,
    SkillInput,
    SkillInvoker,
    SkillMetadata,
    SkillOutput,
    SkillPolicyViolationError,
    SkillRegistry,
    SkillResult,
)
from naf_sdk.skills.audit_skill import AuditSkillInput
from naf_sdk.skills.policy_skill import PolicySkillInput
from naf_sdk.skills.tooling_skill import ToolingSkillInput
from tests.factories.workflow_runtime import DeterministicWorkflowFactory, FrozenClock

pytestmark = pytest.mark.unit

T0 = datetime(2026, 12, 19, 12, 0, tzinfo=UTC)
EXPECTED_VERIFIER_COUNT = 2
EXPECTED_LOOP_ITERATIONS = 2
EXPECTED_RETRY_ATTEMPTS = 2
EXPECTED_TOOL_DURATION_MS = 250.0


@pytest.mark.parametrize(
    ("pattern", "thread_id"),
    [
        (WorkflowPattern.CLASSIFY_AND_ACT, "thread-classify"),
        (WorkflowPattern.FANOUT_AND_SYNTHESIZE, "thread-fanout"),
        (WorkflowPattern.ADVERSARIAL_VERIFICATION, "thread-adversarial"),
        (WorkflowPattern.GENERATE_AND_FILTER, "thread-generate"),
        (WorkflowPattern.TOURNAMENT, "thread-tournament"),
        (WorkflowPattern.LOOP_UNTIL_DONE, "thread-loop"),
    ],
)
def test_each_canonical_pattern_runs_with_explicit_local_dependencies_and_checkpoint(
    pattern: WorkflowPattern,
    thread_id: str,
) -> None:
    saver = InMemorySaver()
    factory = DeterministicWorkflowFactory(checkpointer=saver, clock=FrozenClock(T0))
    case = factory.compile_case(pattern)
    config = {"configurable": {"thread_id": thread_id}}

    result = case.compiled.graph.invoke(case.input, config=config)

    assert factory.model.api_key is None
    assert factory.model.outbound_enabled is False
    assert factory.retriever.outbound_enabled is False
    assert factory.tool_connector.external_egress is False
    assert factory.tool_connector.egress_calls == 0

    snapshot = case.compiled.graph.get_state(config)
    assert snapshot.values

    # Reusing the same in-memory saver exposes the last committed graph state.
    restored = DeterministicWorkflowFactory(checkpointer=saver, clock=FrozenClock(T0))
    restored_case = restored.compile_case(pattern)
    restored_snapshot = restored_case.compiled.graph.get_state(config)
    assert restored_snapshot.values == snapshot.values

    if pattern is WorkflowPattern.CLASSIFY_AND_ACT:
        assert result["result"] == "local:help"
        assert ("classify", "help") in factory.model.calls
    elif pattern is WorkflowPattern.FANOUT_AND_SYNTHESIZE:
        assert set(result["results"]) == {"retrieved:a", "retrieved:b"}
        assert set(result["summary"].split("|")) == {"retrieved:a", "retrieved:b"}
    elif pattern is WorkflowPattern.ADVERSARIAL_VERIFICATION:
        assert result["passed"] is True
        assert len(result["verdicts"]) == EXPECTED_VERIFIER_COUNT
        assert factory.audit.records == [("policy_check", "generated:answer")]
    elif pattern is WorkflowPattern.GENERATE_AND_FILTER:
        assert [idea["value"] for idea in result["kept"]] == ["keep:alpha"]
        assert [idea["value"] for idea in result["discarded"]] == ["discard:beta"]
    elif pattern is WorkflowPattern.TOURNAMENT:
        assert result["winner"]["name"] == "attempt-b"
        assert result["winner"]["value"] == "longer"
    else:
        assert result["value"] == "seed:1:2"
        assert result["iterations"] == EXPECTED_LOOP_ITERATIONS
        assert result["done"] is True


def test_workflow_compiler_passes_injected_retry_policy_to_nodes() -> None:
    attempts = 0

    def flaky_worker(value: str, iteration: int) -> str:
        nonlocal attempts
        attempts += 1
        if attempts == 1:
            raise TimeoutError("transient adapter timeout")
        return f"{value}:{iteration}"

    retry = RetryPolicy(
        initial_interval=0.0,
        backoff_factor=1.0,
        max_interval=0.0,
        max_attempts=2,
        jitter=False,
        retry_on=(TimeoutError,),
    )
    factory = DeterministicWorkflowFactory(
        retry_policy=retry,
        clock=FrozenClock(T0),
    )
    case = factory.compile_case(
        WorkflowPattern.LOOP_UNTIL_DONE,
        adapter_overrides={"worker": flaky_worker, "done": lambda _value: True},
    )

    result = case.compiled.graph.invoke(case.input)

    assert attempts == EXPECTED_RETRY_ATTEMPTS
    assert result["value"] == "seed:1"
    assert result["iterations"] == 1


def test_non_retryable_adapter_failure_is_not_retried() -> None:
    attempts = 0

    def broken_worker(_value: str, _iteration: int) -> str:
        nonlocal attempts
        attempts += 1
        raise ValueError("deterministic adapter failure")

    retry = RetryPolicy(
        initial_interval=0.0,
        backoff_factor=1.0,
        max_interval=0.0,
        max_attempts=3,
        jitter=False,
        retry_on=(TimeoutError,),
    )
    factory = DeterministicWorkflowFactory(retry_policy=retry, clock=FrozenClock(T0))
    case = factory.compile_case(
        WorkflowPattern.LOOP_UNTIL_DONE,
        adapter_overrides={"worker": broken_worker},
    )

    with pytest.raises(ValueError, match="deterministic adapter failure"):
        case.compiled.graph.invoke(case.input)

    assert attempts == 1


def test_missing_adapter_fails_before_graph_execution() -> None:
    factory = DeterministicWorkflowFactory(clock=FrozenClock(T0))
    with pytest.raises(WorkflowCompilationError, match="adapter"):
        factory.compile_case(
            WorkflowPattern.LOOP_UNTIL_DONE,
            adapter_overrides={"worker": None},  # type: ignore[dict-item]
        )


class _Input(SkillInput):
    value: str


class _Output(SkillOutput):
    value: str


class _RecordingSkill(Skill[_Input, _Output]):
    input_schema = _Input
    output_schema = _Output

    def __init__(self) -> None:
        super().__init__(
            SkillMetadata(
                id="recording",
                version="1.0.0",
                name="Recording",
                description="Records whether execution reached the skill.",
            )
        )
        self.calls = 0

    async def execute(self, context: SkillExecutionContext, payload: _Input) -> _Output:
        self.calls += 1
        return _Output(value=payload.value)


class _AllowPolicyHooks:
    async def inspect_request(self, context, skill, raw_payload) -> None:
        return None

    async def before_execute(self, context, skill, payload) -> None:
        return None

    async def after_execute(self, context, skill, output) -> None:
        return None


def test_skill_invoker_uses_injected_clock_for_deadline_without_sleep() -> None:
    clock = FrozenClock(T0)
    skill = _RecordingSkill()
    context = SkillExecutionContext(
        tenant_id="tenant-a",
        workflow_id="workflow-a",
        run_id="run-a",
        step_id="recording",
        deadline_at=T0 - timedelta(seconds=1),
    )
    result = _run_skill_invoker(
        SkillInvoker(_AllowPolicyHooks(), clock=clock),
        skill,
        context,
    )

    assert result.status is WorkflowRunStatus.FAILED
    assert result.error is not None
    assert result.error.code is SkillErrorCode.TIMEOUT
    assert skill.calls == 0


def _run_skill_invoker(
    invoker: SkillInvoker,
    skill: _RecordingSkill,
    context: SkillExecutionContext,
) -> SkillResult[_Output]:
    return asyncio.run(invoker.invoke(skill, context, {"value": "deterministic"}))


def test_policy_skill_uses_injected_clock_and_fails_closed_on_external_egress() -> None:
    factory = DeterministicWorkflowFactory(clock=FrozenClock(T0))
    policy = factory.make_policy_skill()
    allowed = asyncio.run(
        policy.execute(
            SkillExecutionContext(
                tenant_id="tenant-a",
                workflow_id="workflow-a",
                run_id="run-a",
                step_id="policy",
            ),
            PolicySkillInput(operation="skill.execute", capability="agent.invoke"),
        )
    )
    assert allowed.evaluated_at == T0

    with pytest.raises(SkillPolicyViolationError) as blocked:
        asyncio.run(
            policy.execute(
                SkillExecutionContext(
                    tenant_id="tenant-a",
                    workflow_id="workflow-a",
                    run_id="run-a",
                    step_id="policy",
                ),
                PolicySkillInput(
                    operation="egress.request",
                    connector_id="external-provider",
                ),
            )
        )
    assert blocked.value.rule_id == "outbound_disabled"


def test_audit_skill_uses_injected_clock_and_deterministic_event_identity() -> None:
    factory = DeterministicWorkflowFactory(clock=FrozenClock(T0))
    skill, store = factory.make_audit_skill()
    context = SkillExecutionContext(
        tenant_id="tenant-a",
        workflow_id="workflow-a",
        run_id="run-a",
        step_id="audit",
    )
    result = asyncio.run(
        skill.execute(
            context,
            AuditSkillInput(
                event_type=EventType.AUDIT,
                subject_id="workflow-a",
                message="completed",
                payload={"outcome": "approved"},
            ),
        )
    )

    saved = store.list("tenant-a")
    assert result.event_id == "evt_deterministic"
    assert len(saved) == 1
    assert saved[0].created_at == T0


def test_tooling_skill_uses_injected_monotonic_clock_and_local_adapter() -> None:
    import asyncio

    factory = DeterministicWorkflowFactory(clock=FrozenClock(T0))
    skill, adapter = factory.make_tooling_skill()
    context = SkillExecutionContext(
        tenant_id="tenant-a",
        workflow_id="workflow-a",
        run_id="run-a",
        step_id="tooling",
    )

    result = asyncio.run(
        skill.execute(
            context,
            ToolingSkillInput(
                tool_id="local-echo",
                arguments={"text": "hello"},
            ),
        )
    )

    assert result.result == {"result": "hello"}
    assert result.duration_ms == EXPECTED_TOOL_DURATION_MS
    assert adapter.calls == [{"text": "hello"}]


def test_retrieval_bindings_resolve_only_to_deterministic_in_memory_adapters() -> None:
    factory = DeterministicWorkflowFactory(clock=FrozenClock(T0))
    config = factory.make_retrieval_config()

    bindings = resolve_retrieval_bindings(config, resolver=factory.retrieval_resolver)

    assert bindings.vector_sources == (factory.retrieval_resolver.vector,)
    assert bindings.embedder is factory.retrieval_resolver.embedder
    assert bindings.graph is factory.retrieval_resolver.graph
    assert bindings.reranker is factory.retrieval_resolver.reranker


def test_skill_registries_remain_runtime_scoped_in_deterministic_factory_context() -> None:
    first = SkillRegistry()
    second = SkillRegistry()

    class RegistrySkill(_RecordingSkill):
        def __init__(self) -> None:
            super().__init__()
            self.metadata = SkillMetadata(
                id="registry-test",
                version="1.0.0",
                name="Registry test",
                description="A test-only registered skill.",
            )

    registered = RegistrySkill()
    first.register(registered)

    assert first.resolve("registry-test") is registered
    assert second.list_skills() == ()
