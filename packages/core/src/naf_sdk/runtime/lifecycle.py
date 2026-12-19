"""Pure, injected-clock lifecycle transitions for workflow and step runs."""

from __future__ import annotations

from datetime import datetime
from typing import Protocol

from naf_sdk.contracts.models import WorkflowRun, WorkflowRunStatus, WorkflowStepRun


class SkillResultLike(Protocol):
    """Minimal safe-result interface consumed by the lifecycle boundary."""

    @property
    def status(self) -> WorkflowRunStatus:
        """Return the terminal status without exposing mutable state."""

        ...

    def to_dict(self) -> dict[str, object]:
        """Return the externally safe result envelope."""

        ...


_TERMINAL_STATUSES = frozenset(
    {
        WorkflowRunStatus.SUCCEEDED,
        WorkflowRunStatus.FAILED,
        WorkflowRunStatus.BLOCKED,
        WorkflowRunStatus.CANCELLED,
    }
)


class WorkflowLifecycleError(ValueError):
    """Raised when a workflow or step run receives an invalid state transition."""


def _validate_transition_time(at: datetime) -> None:
    if at.tzinfo is None or at.utcoffset() is None:
        raise WorkflowLifecycleError("Lifecycle timestamps must be timezone-aware.")


def _validate_terminal_payload(
    status: WorkflowRunStatus,
    *,
    output: dict[str, object] | None,
    error: dict[str, object] | None,
) -> None:
    if status is WorkflowRunStatus.SUCCEEDED:
        if error is not None:
            raise WorkflowLifecycleError("Succeeded runs cannot contain an error.")
    elif status in _TERMINAL_STATUSES:
        if error is None or output is not None:
            raise WorkflowLifecycleError(
                "Failed, blocked and cancelled runs require only a redacted error."
            )


def transition_workflow_run(
    run: WorkflowRun,
    status: WorkflowRunStatus,
    *,
    at: datetime,
    output: dict[str, object] | None = None,
    error: dict[str, object] | None = None,
) -> WorkflowRun:
    """Return a validated immutable workflow-run state after one legal transition."""

    _validate_transition_time(at)

    if status is run.status:
        if (
            status is WorkflowRunStatus.RUNNING
            and run.started_at == at
            and output is None
            and error is None
        ):
            return run
        if (
            status in _TERMINAL_STATUSES
            and run.finished_at == at
            and (run.output == (output or {}))
            and run.error == error
        ):
            return run
        raise WorkflowLifecycleError("Conflicting duplicate workflow transition.")

    if run.status is WorkflowRunStatus.PENDING and status is WorkflowRunStatus.RUNNING:
        if output is not None or error is not None:
            raise WorkflowLifecycleError("A running workflow cannot publish a result.")
        return WorkflowRun.model_validate(
            {
                **run.model_dump(),
                "status": status,
                "started_at": at,
                "finished_at": None,
                "output": {},
                "error": None,
            }
        )

    if run.status is not WorkflowRunStatus.RUNNING or status not in _TERMINAL_STATUSES:
        raise WorkflowLifecycleError(
            f"Invalid workflow transition: {run.status.value} -> {status.value}."
        )
    if run.started_at is not None and at < run.started_at:
        raise WorkflowLifecycleError("A workflow cannot finish before it starts.")

    _validate_terminal_payload(status, output=output, error=error)
    return WorkflowRun.model_validate(
        {
            **run.model_dump(),
            "status": status,
            "finished_at": at,
            "output": output or {},
            "error": error,
        }
    )


def transition_step_run(
    step_run: WorkflowStepRun,
    status: WorkflowRunStatus,
    *,
    at: datetime,
    output: dict[str, object] | None = None,
    error: dict[str, object] | None = None,
    checkpoint_ref: str | None = None,
) -> WorkflowStepRun:
    """Return a validated immutable step-run state after one legal transition."""

    _validate_transition_time(at)

    if status is step_run.status:
        if (
            status is WorkflowRunStatus.RUNNING
            and step_run.started_at == at
            and output is None
            and error is None
            and (checkpoint_ref is None or checkpoint_ref == step_run.checkpoint_ref)
        ):
            return step_run
        if (
            status in _TERMINAL_STATUSES
            and step_run.finished_at == at
            and step_run.output == output
            and step_run.error == error
            and (checkpoint_ref is None or checkpoint_ref == step_run.checkpoint_ref)
        ):
            return step_run
        raise WorkflowLifecycleError("Conflicting duplicate step transition.")

    if step_run.status is WorkflowRunStatus.PENDING and status is WorkflowRunStatus.RUNNING:
        if output is not None or error is not None:
            raise WorkflowLifecycleError("A running step cannot publish a result.")
        return WorkflowStepRun.model_validate(
            {
                **step_run.model_dump(),
                "status": status,
                "started_at": at,
                "finished_at": None,
                "output": None,
                "error": None,
                "checkpoint_ref": checkpoint_ref or step_run.checkpoint_ref,
            }
        )

    if step_run.status is not WorkflowRunStatus.RUNNING or status not in _TERMINAL_STATUSES:
        raise WorkflowLifecycleError(
            f"Invalid step transition: {step_run.status.value} -> {status.value}."
        )
    if step_run.started_at is not None and at < step_run.started_at:
        raise WorkflowLifecycleError("A step cannot finish before it starts.")

    _validate_terminal_payload(status, output=output, error=error)
    return WorkflowStepRun.model_validate(
        {
            **step_run.model_dump(),
            "status": status,
            "finished_at": at,
            "output": output if status is WorkflowRunStatus.SUCCEEDED else None,
            "error": error,
            "checkpoint_ref": checkpoint_ref or step_run.checkpoint_ref,
        }
    )


def transition_step_run_from_result(
    step_run: WorkflowStepRun,
    result: SkillResultLike,
    *,
    at: datetime,
    checkpoint_ref: str | None = None,
) -> WorkflowStepRun:
    """Persist only SkillResult's safe serialization; internal exception causes stay private."""

    payload = result.to_dict()
    output = payload.get("output")
    error = payload.get("error")
    if result.status is WorkflowRunStatus.SUCCEEDED:
        if not isinstance(output, dict):
            raise WorkflowLifecycleError("Successful skill results require a serialized output.")
        return transition_step_run(
            step_run,
            result.status,
            at=at,
            output=output,
            checkpoint_ref=checkpoint_ref,
        )
    if not isinstance(error, dict):
        raise WorkflowLifecycleError("Unsuccessful skill results require a safe error envelope.")
    return transition_step_run(
        step_run,
        result.status,
        at=at,
        error=error,
        checkpoint_ref=checkpoint_ref,
    )
