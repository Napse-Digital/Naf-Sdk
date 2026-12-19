"""Deterministic lifecycle tests for workflow and step runs (F4.3 Task 3.3)."""

import asyncio
from datetime import UTC, datetime, timedelta

import pytest
from naf_sdk.contracts import WorkflowRun, WorkflowRunStatus, WorkflowStepRun
from naf_sdk.runtime import (
    WorkflowLifecycleError,
    transition_step_run,
    transition_step_run_from_result,
    transition_workflow_run,
)
from naf_sdk.skills import (
    SkillError,
    SkillPolicyViolationError,
    SkillResult,
)


class FakeSkillResult:
    def __init__(self, status: WorkflowRunStatus, payload: dict[str, object]) -> None:
        self._status = status
        self.payload = payload

    @property
    def status(self) -> WorkflowRunStatus:
        return self._status

    def to_dict(self) -> dict[str, object]:
        return self.payload


pytestmark = pytest.mark.unit

T0 = datetime(2026, 12, 18, 12, 0, tzinfo=UTC)
T1 = T0 + timedelta(seconds=3)
T2 = T1 + timedelta(seconds=5)


def make_workflow_run() -> WorkflowRun:
    return WorkflowRun(id="run-1", workflow_id="workflow-1")


def make_step_run() -> WorkflowStepRun:
    return WorkflowStepRun(
        id="step-run-1",
        workflow_run_id="run-1",
        step_id="step-1",
        checkpoint_ref="checkpoint://run-1/step-1",
    )


def test_workflow_run_transitions_pending_running_succeeded_with_injected_clock():
    pending = make_workflow_run()

    running = transition_workflow_run(pending, WorkflowRunStatus.RUNNING, at=T0)
    succeeded = transition_workflow_run(
        running,
        WorkflowRunStatus.SUCCEEDED,
        at=T1,
        output={"answer": "42"},
    )

    assert running.status is WorkflowRunStatus.RUNNING
    assert running.started_at == T0
    assert running.finished_at is None
    assert succeeded.status is WorkflowRunStatus.SUCCEEDED
    assert succeeded.finished_at == T1
    assert succeeded.output == {"answer": "42"}


@pytest.mark.parametrize(
    "terminal",
    [
        WorkflowRunStatus.SUCCEEDED,
        WorkflowRunStatus.FAILED,
        WorkflowRunStatus.BLOCKED,
        WorkflowRunStatus.CANCELLED,
    ],
)
def test_workflow_run_supports_each_terminal_outcome(terminal):
    running = transition_workflow_run(make_workflow_run(), WorkflowRunStatus.RUNNING, at=T0)
    if terminal is WorkflowRunStatus.SUCCEEDED:
        result = transition_workflow_run(running, terminal, at=T1, output={"result": "ok"})
        assert result.output == {"result": "ok"}
        assert result.error is None
    else:
        result = transition_workflow_run(
            running, terminal, at=T1, error={"code": terminal.value, "message": "safe"}
        )
        assert result.error == {"code": terminal.value, "message": "safe"}

    assert result.status is terminal
    assert result.finished_at == T1


def test_workflow_run_rejects_invalid_transition_and_conflicting_terminal_update():
    pending = make_workflow_run()
    with pytest.raises(WorkflowLifecycleError):
        transition_workflow_run(pending, WorkflowRunStatus.SUCCEEDED, at=T1)

    running = transition_workflow_run(pending, WorkflowRunStatus.RUNNING, at=T0)
    succeeded = transition_workflow_run(
        running,
        WorkflowRunStatus.SUCCEEDED,
        at=T1,
        output={"value": "ok"},
    )
    with pytest.raises(WorkflowLifecycleError):
        transition_workflow_run(
            succeeded,
            WorkflowRunStatus.FAILED,
            at=T2,
            error={"code": "failed"},
        )


def test_identical_workflow_transition_is_idempotent():
    pending = make_workflow_run()
    running = transition_workflow_run(pending, WorkflowRunStatus.RUNNING, at=T0)

    assert transition_workflow_run(running, WorkflowRunStatus.RUNNING, at=T0) == running


def test_step_run_tracks_attempt_timestamps_checkpoint_and_safe_result():
    pending = make_step_run()
    running = transition_step_run(pending, WorkflowRunStatus.RUNNING, at=T0)
    succeeded = transition_step_run(
        running,
        WorkflowRunStatus.SUCCEEDED,
        at=T1,
        output={"result": "ok"},
    )

    assert running.attempt == 1
    assert running.started_at == T0
    assert succeeded.finished_at == T1
    assert succeeded.output == {"result": "ok"}
    assert succeeded.checkpoint_ref == "checkpoint://run-1/step-1"


def test_step_run_rejects_terminal_reexecution_to_prevent_duplicate_side_effects():
    running = transition_step_run(make_step_run(), WorkflowRunStatus.RUNNING, at=T0)
    succeeded = transition_step_run(
        running,
        WorkflowRunStatus.SUCCEEDED,
        at=T1,
        output={"result": "committed"},
    )

    with pytest.raises(WorkflowLifecycleError):
        transition_step_run(succeeded, WorkflowRunStatus.RUNNING, at=T2)


def test_step_run_rejects_naive_timestamps():
    with pytest.raises(WorkflowLifecycleError):
        transition_step_run(
            make_step_run(),
            WorkflowRunStatus.RUNNING,
            at=datetime(2026, 12, 18, 12, 0),
        )


def test_step_run_contract_is_immutable_and_rejects_invalid_attempt():
    with pytest.raises(ValueError):
        WorkflowStepRun(
            id="invalid-attempt",
            workflow_run_id="run-1",
            step_id="step-1",
            attempt=0,
        )


@pytest.mark.parametrize(
    ("exception", "expected_status"),
    [
        (TimeoutError(), WorkflowRunStatus.FAILED),
        (asyncio.CancelledError(), WorkflowRunStatus.CANCELLED),
        (SkillPolicyViolationError("policy-a", "rule-a"), WorkflowRunStatus.BLOCKED),
    ],
)
def test_step_run_maps_skill_timeout_cancel_and_policy_block(exception, expected_status):
    skill_error = SkillError.from_exception(exception)
    if expected_status is WorkflowRunStatus.CANCELLED:
        result = SkillResult.cancelled(skill_error)
    elif expected_status is WorkflowRunStatus.BLOCKED:
        result = SkillResult.blocked(skill_error)
    else:
        result = SkillResult.failed(skill_error)

    running = transition_step_run(make_step_run(), WorkflowRunStatus.RUNNING, at=T0)
    finished = transition_step_run_from_result(running, result, at=T1)

    assert finished.status is expected_status
    assert finished.finished_at == T1
    assert finished.error is not None
    assert "cause" not in finished.error


def test_step_run_from_skill_result_never_persists_internal_exception_cause():
    error = SkillError.from_exception(RuntimeError("secret endpoint and token"))
    result = SkillResult.failed(error)
    running = transition_step_run(make_step_run(), WorkflowRunStatus.RUNNING, at=T0)

    finished = transition_step_run_from_result(running, result, at=T1)

    assert finished.error is not None
    assert "secret endpoint and token" not in str(finished.error)
    assert "cause" not in finished.error


def test_run_contract_rejects_sensitive_keys_in_result_payloads():
    with pytest.raises(ValueError, match="sensitive field name"):
        WorkflowRun(
            id="unsafe-run",
            workflow_id="workflow-1",
            output={"nested": {"api_key": "must-not-be-stored"}},
        )
    with pytest.raises(ValueError, match="sensitive field name"):
        WorkflowStepRun(
            id="unsafe-step",
            workflow_run_id="run-1",
            step_id="step-1",
            output={"nested": {"api_key": "must-not-be-stored"}},
        )


def test_workflow_run_rejects_invalid_terminal_payloads_and_early_finish():
    running = transition_workflow_run(make_workflow_run(), WorkflowRunStatus.RUNNING, at=T0)

    with pytest.raises(WorkflowLifecycleError):
        transition_workflow_run(
            running, WorkflowRunStatus.SUCCEEDED, at=T1, error={"code": "unexpected"}
        )
    with pytest.raises(WorkflowLifecycleError):
        transition_workflow_run(running, WorkflowRunStatus.FAILED, at=T1)
    with pytest.raises(WorkflowLifecycleError):
        transition_workflow_run(
            running,
            WorkflowRunStatus.FAILED,
            at=T1,
            output={"partial": "not allowed"},
            error={"code": "failed"},
        )
    with pytest.raises(WorkflowLifecycleError):
        transition_workflow_run(
            running,
            WorkflowRunStatus.SUCCEEDED,
            at=T0 - timedelta(seconds=1),
            output={"result": "early"},
        )


def test_workflow_run_start_rejects_result_payload_and_terminal_duplicate_is_idempotent():
    with pytest.raises(WorkflowLifecycleError):
        transition_workflow_run(
            make_workflow_run(),
            WorkflowRunStatus.RUNNING,
            at=T0,
            output={"too_early": True},
        )

    running = transition_workflow_run(make_workflow_run(), WorkflowRunStatus.RUNNING, at=T0)
    succeeded = transition_workflow_run(
        running, WorkflowRunStatus.SUCCEEDED, at=T1, output={"result": "ok"}
    )
    assert (
        transition_workflow_run(
            succeeded, WorkflowRunStatus.SUCCEEDED, at=T1, output={"result": "ok"}
        )
        is succeeded
    )
    with pytest.raises(WorkflowLifecycleError):
        transition_workflow_run(
            succeeded, WorkflowRunStatus.SUCCEEDED, at=T1, output={"result": "changed"}
        )


def test_step_run_start_and_terminal_duplicates_are_idempotent():
    running = transition_step_run(make_step_run(), WorkflowRunStatus.RUNNING, at=T0)
    assert transition_step_run(running, WorkflowRunStatus.RUNNING, at=T0) is running

    succeeded = transition_step_run(
        running, WorkflowRunStatus.SUCCEEDED, at=T1, output={"result": "ok"}
    )
    assert (
        transition_step_run(succeeded, WorkflowRunStatus.SUCCEEDED, at=T1, output={"result": "ok"})
        is succeeded
    )
    with pytest.raises(WorkflowLifecycleError):
        transition_step_run(
            succeeded, WorkflowRunStatus.SUCCEEDED, at=T1, output={"result": "changed"}
        )


def test_step_run_rejects_invalid_start_payload_and_finish_before_start():
    with pytest.raises(WorkflowLifecycleError):
        transition_step_run(
            make_step_run(),
            WorkflowRunStatus.RUNNING,
            at=T0,
            error={"code": "too_early"},
        )

    running = transition_step_run(make_step_run(), WorkflowRunStatus.RUNNING, at=T1)
    with pytest.raises(WorkflowLifecycleError):
        transition_step_run(
            running,
            WorkflowRunStatus.SUCCEEDED,
            at=T0,
            output={"result": "early"},
        )


def test_step_run_from_skill_result_accepts_successful_safe_output():
    running = transition_step_run(make_step_run(), WorkflowRunStatus.RUNNING, at=T0)
    result = FakeSkillResult(
        WorkflowRunStatus.SUCCEEDED, {"output": {"value": "safe"}, "error": None}
    )

    finished = transition_step_run_from_result(running, result, at=T1)

    assert finished.status is WorkflowRunStatus.SUCCEEDED
    assert finished.output == {"value": "safe"}


def test_step_run_from_skill_result_rejects_missing_output_or_error_envelopes():
    running = transition_step_run(make_step_run(), WorkflowRunStatus.RUNNING, at=T0)
    success_without_output = FakeSkillResult(
        WorkflowRunStatus.SUCCEEDED, {"output": None, "error": None}
    )
    failure_without_error = FakeSkillResult(
        WorkflowRunStatus.FAILED, {"output": None, "error": None}
    )

    with pytest.raises(WorkflowLifecycleError):
        transition_step_run_from_result(running, success_without_output, at=T1)
    with pytest.raises(WorkflowLifecycleError):
        transition_step_run_from_result(running, failure_without_error, at=T1)
