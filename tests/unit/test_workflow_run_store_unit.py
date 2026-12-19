"""Tenant-scoped workflow run and step persistence contract tests (F4.4 Task 4.1)."""

from datetime import UTC, datetime

import pytest
from naf_sdk.contracts import WorkflowRun, WorkflowRunStatus, WorkflowStepRun
from naf_sdk.runtime.persistence import InMemoryWorkflowRunStore

pytestmark = pytest.mark.unit

STARTED_AT = datetime(2026, 12, 19, 1, 0, tzinfo=UTC)
FINISHED_AT = datetime(2026, 12, 19, 1, 5, tzinfo=UTC)


def make_run(**changes: object) -> WorkflowRun:
    fields: dict[str, object] = {
        "id": "run-1",
        "workflow_id": "workflow-1",
        "started_at": STARTED_AT,
    }
    fields.update(changes)
    return WorkflowRun.model_validate(fields)


def make_step_run(**changes: object) -> WorkflowStepRun:
    fields: dict[str, object] = {
        "id": "step-run-1",
        "workflow_run_id": "run-1",
        "step_id": "step-1",
        "status": WorkflowRunStatus.SUCCEEDED,
        "attempt": 1,
        "started_at": STARTED_AT,
        "finished_at": FINISHED_AT,
        "output": {"result": "ok"},
        "checkpoint_ref": "run-1",
    }
    fields.update(changes)
    return WorkflowStepRun.model_validate(fields)


def test_in_memory_store_round_trips_run_and_step_attempts() -> None:
    store = InMemoryWorkflowRunStore(tenant_id="tenant-a")
    run = make_run()
    step_run = make_step_run()

    store.save_run(run)
    store.save_step_run(step_run)

    assert store.get_run(run.id) == run
    assert store.get_step_run(step_run.id) == step_run
    assert store.list_step_runs(run.id) == (step_run,)


def test_in_memory_store_updates_run_and_step_by_stable_identity() -> None:
    store = InMemoryWorkflowRunStore(tenant_id="tenant-a")
    pending = make_run()
    succeeded = pending.model_copy(
        update={
            "status": WorkflowRunStatus.SUCCEEDED,
            "finished_at": FINISHED_AT,
            "output": {"result": "done"},
        }
    )
    pending_step = WorkflowStepRun(
        id="step-run-1",
        workflow_run_id=pending.id,
        step_id="step-1",
    )
    completed_step = pending_step.model_copy(
        update={
            "status": WorkflowRunStatus.SUCCEEDED,
            "started_at": STARTED_AT,
            "finished_at": FINISHED_AT,
            "output": {"result": "done"},
        }
    )

    store.save_run(pending)
    store.save_run(succeeded)
    store.save_step_run(pending_step)
    store.save_step_run(completed_step)

    assert store.get_run(pending.id) == succeeded
    assert store.get_step_run(pending_step.id) == completed_step


def test_in_memory_store_rejects_step_run_without_parent_run() -> None:
    store = InMemoryWorkflowRunStore(tenant_id="tenant-a")

    with pytest.raises(ValueError, match="parent workflow run"):
        store.save_step_run(make_step_run())


def test_in_memory_store_rejects_duplicate_step_attempt_identity() -> None:
    store = InMemoryWorkflowRunStore(tenant_id="tenant-a")
    store.save_run(make_run())
    store.save_step_run(make_step_run())

    conflicting = make_step_run(id="step-run-2")

    with pytest.raises(ValueError, match="step attempt"):
        store.save_step_run(conflicting)


def test_in_memory_store_orders_step_attempts_deterministically() -> None:
    store = InMemoryWorkflowRunStore(tenant_id="tenant-a")
    store.save_run(make_run())
    second = make_step_run(id="step-run-2", attempt=2)
    first = make_step_run(id="step-run-1", attempt=1)

    store.save_step_run(second)
    store.save_step_run(first)

    assert store.list_step_runs("run-1") == (first, second)


def test_store_requires_a_non_empty_tenant_id() -> None:
    with pytest.raises(ValueError, match="tenant_id"):
        InMemoryWorkflowRunStore(tenant_id="  ")
