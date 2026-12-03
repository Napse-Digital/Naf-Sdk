import asyncio
from collections.abc import Mapping
from datetime import UTC, datetime, timedelta
from typing import Any, cast

import pytest
from naf_sdk.contracts.models import WorkflowRunStatus
from naf_sdk.skills import (
    Skill,
    SkillInput,
    SkillDependencyUnavailableError,
    SkillErrorCode,
    SkillExecutionContext,
    SkillInput,
    SkillInvoker,
    SkillMetadata,
    SkillOutput,
    SkillPolicyViolationError,
    SkillResult,
)


class InvokeInput(SkillInput):
    value: str


class InvokeOutput(SkillOutput):
    value: str


def make_context(
    *,
    deadline_at: datetime | None = None,
    trace_metadata: Mapping[str, object] | None = None,
) -> SkillExecutionContext:
    return SkillExecutionContext(
        tenant_id="tenant-a",
        workflow_id="workflow-a",
        run_id="run-a",
        step_id="step-a",
        session_id="session-a",
        user_id="user-a",
        deadline_at=deadline_at,
        attempt=2,
        trace_metadata=trace_metadata or {"correlation_id": "corr-a"},
    )


class InvokeSkill(Skill[InvokeInput, InvokeOutput]):
    input_schema = InvokeInput
    output_schema = InvokeOutput

    def __init__(self, events: list[str], *, delay: float = 0) -> None:
        super().__init__(
            SkillMetadata(
                id="invoke",
                version="1.0.0",
                name="Invoke",
                description="Used to verify invocation ordering.",
            )
        )
        self.events = events
        self.delay = delay

    async def execute(
        self,
        context: SkillExecutionContext,
        payload: InvokeInput,
    ) -> InvokeOutput:
        self.events.append("execute")
        if self.delay:
            await asyncio.sleep(self.delay)
        return InvokeOutput(value=payload.value)


class RecordingPolicy:
    def __init__(self, events: list[str]) -> None:
        self.events = events
        self.deny_before = False
        self.deny_after = False
        self.cancel_during_inspection = False

    async def inspect_request(
        self,
        context: SkillExecutionContext,
        skill: Skill[Any, Any],
        raw_payload: object,
    ) -> None:
        self.events.append("inspect")
        if self.cancel_during_inspection:
            raise asyncio.CancelledError

    async def before_execute(
        self,
        context: SkillExecutionContext,
        skill: Skill[InvokeInput, InvokeOutput],
        payload: SkillInput,
    ) -> None:
        self.events.append("before")
        if self.deny_before:
            raise SkillPolicyViolationError("policy-a", "rule-a")

    async def after_execute(
        self,
        context: SkillExecutionContext,
        skill: Skill[InvokeInput, InvokeOutput],
        output: SkillOutput,
    ) -> None:
        self.events.append("after")
        if self.deny_after:
            raise SkillPolicyViolationError("policy-a", "rule-b")


def test_execution_context_is_deeply_immutable_and_detached() -> None:
    source = {"attributes": {"labels": ["safe", "internal"], "sampling": {"rate": 0.5}}}
    context = make_context(trace_metadata={"correlation_id": "corr-a", **source})

    source["attributes"]["labels"].append("mutated")
    metadata = cast(Any, context.trace_metadata)
    assert metadata["attributes"]["labels"] == ("safe", "internal")
    with pytest.raises(TypeError):
        metadata["attributes"]["sampling"]["rate"] = 1.0
    with pytest.raises(AttributeError):
        metadata["attributes"]["labels"].append("mutated")
    with pytest.raises(TypeError):
        cast(Any, context)["tenant_id"] = "tenant-b"

    serialized = cast(Any, context.to_dict())
    assert serialized["trace_metadata"]["attributes"]["labels"] == ["safe", "internal"]
    assert context["tenant_id"] == "tenant-a"
    assert context.correlation_id == "corr-a"


def test_execution_context_rejects_unsafe_or_invalid_metadata() -> None:
    with pytest.raises(ValueError, match="unsupported fields"):
        make_context(trace_metadata={"api_key": "do-not-store"})
    with pytest.raises(ValueError, match="sensitive field name"):
        make_context(trace_metadata={"attributes": {"access_token": "secret"}})
    with pytest.raises(ValueError, match="positive integer"):
        SkillExecutionContext(
            tenant_id="tenant-a",
            workflow_id="workflow-a",
            run_id="run-a",
            step_id="step-a",
            attempt=0,
        )
    with pytest.raises(ValueError, match="timezone-aware"):
        make_context(deadline_at=datetime.now())


@pytest.mark.asyncio
async def test_invoker_enforces_request_validation_policy_execution_and_post_policy_order() -> None:
    events: list[str] = []
    policy = RecordingPolicy(events)
    skill = InvokeSkill(events)
    result = await SkillInvoker(policy).invoke(skill, make_context(), {"value": "hello"})

    assert result.status == WorkflowRunStatus.SUCCEEDED
    assert result.output == InvokeOutput(value="hello")
    assert result.workflow_status == "succeeded"
    assert events == ["inspect", "before", "execute", "after"]


@pytest.mark.asyncio
async def test_input_validation_failure_prevents_typed_policy_and_side_effects() -> None:
    events: list[str] = []
    result = await SkillInvoker(RecordingPolicy(events)).invoke(
        InvokeSkill(events),
        make_context(),
        {"value": "sensitive-value", "extra": "sensitive-value"},
    )

    assert result.status == WorkflowRunStatus.FAILED
    assert result.error is not None
    assert result.error.code == SkillErrorCode.VALIDATION
    assert result.error.cause is not None
    assert "sensitive-value" not in str(result.error.to_dict())
    assert events == ["inspect"]


@pytest.mark.asyncio
async def test_pre_execution_policy_violation_blocks_side_effects() -> None:
    events: list[str] = []
    policy = RecordingPolicy(events)
    policy.deny_before = True
    result = await SkillInvoker(policy).invoke(
        InvokeSkill(events),
        make_context(),
        {"value": "hello"},
    )

    assert result.status == WorkflowRunStatus.BLOCKED
    assert result.output is None
    assert result.error is not None
    assert result.error.code == SkillErrorCode.POLICY_VIOLATION
    assert events == ["inspect", "before"]


@pytest.mark.asyncio
async def test_post_execution_policy_violation_prevents_output_publication() -> None:
    events: list[str] = []
    policy = RecordingPolicy(events)
    policy.deny_after = True
    result = await SkillInvoker(policy).invoke(
        InvokeSkill(events),
        make_context(),
        {"value": "must-not-publish"},
    )

    assert result.status == WorkflowRunStatus.BLOCKED
    assert result.output is None
    assert result.error is not None
    assert result.error.code == SkillErrorCode.POLICY_VIOLATION
    assert events == ["inspect", "before", "execute", "after"]


@pytest.mark.asyncio
async def test_expired_deadline_returns_retryable_timeout_result() -> None:
    events: list[str] = []
    context = make_context(deadline_at=datetime.now(UTC) - timedelta(seconds=1))
    result = await SkillInvoker(RecordingPolicy(events)).invoke(
        InvokeSkill(events),
        context,
        {"value": "hello"},
    )

    assert result.status == WorkflowRunStatus.FAILED
    assert result.error is not None
    assert result.error.code == SkillErrorCode.TIMEOUT
    assert result.error.retryable is True
    assert events == []


@pytest.mark.asyncio
async def test_dependency_failure_is_typed_retryable_and_preserves_cause() -> None:
    class UnavailableSkill(InvokeSkill):
        async def execute(
            self,
            context: SkillExecutionContext,
            payload: InvokeInput,
        ) -> InvokeOutput:
            raise SkillDependencyUnavailableError("vector-store")

    events: list[str] = []
    result = await SkillInvoker(RecordingPolicy(events)).invoke(
        UnavailableSkill(events),
        make_context(),
        {"value": "hello"},
    )

    assert result.status == WorkflowRunStatus.FAILED
    assert result.error is not None
    assert result.error.code == SkillErrorCode.DEPENDENCY_UNAVAILABLE
    assert result.error.retryable is True
    assert isinstance(result.error.cause, SkillDependencyUnavailableError)
    assert "vector-store" in str(result.error.to_dict())


@pytest.mark.asyncio
async def test_cancellation_maps_to_cancelled_result() -> None:
    events: list[str] = []
    policy = RecordingPolicy(events)
    policy.cancel_during_inspection = True
    result = await SkillInvoker(policy).invoke(
        InvokeSkill(events),
        make_context(),
        {"value": "hello"},
    )

    assert result.status == WorkflowRunStatus.CANCELLED
    assert result.error is not None
    assert result.error.code == SkillErrorCode.CANCELLED
    assert isinstance(result.error.cause, asyncio.CancelledError)


@pytest.mark.asyncio
async def test_timeout_during_execution_maps_to_timeout() -> None:
    events: list[str] = []
    context = make_context(deadline_at=datetime.now(UTC) + timedelta(milliseconds=10))
    result = await SkillInvoker(RecordingPolicy(events)).invoke(
        InvokeSkill(events, delay=0.1),
        context,
        {"value": "hello"},
    )

    assert result.status == WorkflowRunStatus.FAILED
    assert result.error is not None
    assert result.error.code == SkillErrorCode.TIMEOUT
    assert events == ["inspect", "before", "execute"]


@pytest.mark.asyncio
async def test_output_validation_failure_prevents_post_policy_and_publication() -> None:
    class InvalidOutputSkill(InvokeSkill):
        async def execute(
            self,
            context: SkillExecutionContext,
            payload: InvokeInput,
        ) -> InvokeOutput:
            self.events.append("execute")
            return InvokeOutput.model_construct(value=123)

    events: list[str] = []
    result = await SkillInvoker(RecordingPolicy(events)).invoke(
        InvalidOutputSkill(events),
        make_context(),
        {"value": "hello"},
    )

    assert result.status == WorkflowRunStatus.FAILED
    assert result.error is not None
    assert result.error.code == SkillErrorCode.VALIDATION
    assert events == ["inspect", "before", "execute"]


@pytest.mark.asyncio
async def test_unexpected_exception_is_redacted_but_preserved_as_internal_cause() -> None:
    class ExplodingSkill(InvokeSkill):
        async def execute(
            self,
            context: SkillExecutionContext,
            payload: InvokeInput,
        ) -> InvokeOutput:
            raise RuntimeError("secret backend endpoint and token")

    events: list[str] = []
    result = await SkillInvoker(RecordingPolicy(events)).invoke(
        ExplodingSkill(events),
        make_context(),
        {"value": "hello"},
    )

    assert result.status == WorkflowRunStatus.FAILED
    assert result.error is not None
    assert result.error.code == SkillErrorCode.EXECUTION
    assert isinstance(result.error.cause, RuntimeError)
    assert "secret backend endpoint and token" not in str(result.error.to_dict())


def test_skill_result_rejects_ambiguous_state_combinations() -> None:
    with pytest.raises(ValueError, match="Succeeded results require output"):
        SkillResult(status=WorkflowRunStatus.SUCCEEDED)
    with pytest.raises(ValueError, match="require only an error"):
        SkillResult(
            status=WorkflowRunStatus.BLOCKED,
            output=InvokeOutput(value="not-publishable"),
        )


def test_skill_invoker_requires_an_explicit_policy_hook() -> None:
    with pytest.raises(TypeError, match="requires an explicit policy_hooks"):
        SkillInvoker(None)  # type: ignore[arg-type]
