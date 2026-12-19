"""Durable LangGraph checkpoint persistence and tenant RLS integration tests."""

from __future__ import annotations

import os
import subprocess
import sys
import uuid
from datetime import UTC, datetime
from typing import TypedDict

import psycopg
import pytest
from langgraph.graph import END, START, StateGraph
from psycopg.errors import InsufficientPrivilege
from naf_sdk.contracts import WorkflowRun, WorkflowRunStatus
from naf_sdk.runtime.persistence import PostgresWorkflowRunStore
from naf_sdk.runtime.checkpoint import postgres_workflow_checkpoint

pytestmark = pytest.mark.integration
DSN = os.environ.get("NAF_DATABASE_URL", "postgresql://naf:naf@localhost:5432/naf")
RLS_ROLE = "naf_workflow_rls_test"


class CounterState(TypedDict):
    count: int


def _counter_graph(checkpointer):
    def increment(state: CounterState) -> CounterState:
        return {"count": state["count"] + 1}

    builder = StateGraph(CounterState)
    builder.add_node("increment", increment)
    builder.add_edge(START, "increment")
    builder.add_edge("increment", END)
    return builder.compile(checkpointer=checkpointer)


def test_postgres_checkpointer_restores_state_in_a_new_process_and_enforces_tenant_rls(
    services_up: bool,
) -> None:
    at = datetime(2026, 12, 19, 2, 0, tzinfo=UTC)
    tenant_a = f"checkpoint-a-{uuid.uuid4().hex[:8]}"
    tenant_b = f"checkpoint-b-{uuid.uuid4().hex[:8]}"
    run_id = f"run-{uuid.uuid4().hex}"
    run = WorkflowRun(
        id=run_id,
        workflow_id="workflow-checkpoint-integration",
        status=WorkflowRunStatus.RUNNING,
        started_at=at,
    )
    store_a = PostgresWorkflowRunStore(DSN, tenant_id=tenant_a, role=RLS_ROLE)
    store_b = PostgresWorkflowRunStore(DSN, tenant_id=tenant_b, role=RLS_ROLE)
    store_a.save_run(run)

    try:
        with postgres_workflow_checkpoint(
            DSN,
            tenant_id=tenant_a,
            workflow_run_id=run_id,
            role=RLS_ROLE,
        ) as session:
            graph = _counter_graph(session.saver)
            result = graph.invoke({"count": 0}, config=session.config)
            assert result == {"count": 1}

        script = """
import os
from typing import TypedDict
from langgraph.graph import END, START, StateGraph
from naf_sdk.runtime.checkpoint import postgres_workflow_checkpoint

class State(TypedDict):
    count: int

def hold(state: State) -> State:
    return state

builder = StateGraph(State)
builder.add_node("hold", hold)
builder.add_edge(START, "hold")
builder.add_edge("hold", END)
with postgres_workflow_checkpoint(
    os.environ["NAF_DATABASE_URL"],
    tenant_id=os.environ["NAF_TEST_TENANT"],
    workflow_run_id=os.environ["NAF_TEST_RUN_ID"],
    role=os.environ["NAF_TEST_ROLE"],
) as session:
    graph = builder.compile(checkpointer=session.saver)
    snapshot = graph.get_state(session.config)
    assert snapshot.values == {"count": 1}, snapshot.values
"""
        env = os.environ.copy()
        env.update(
            {
                "NAF_DATABASE_URL": DSN,
                "NAF_TEST_TENANT": tenant_a,
                "NAF_TEST_RUN_ID": run_id,
                "NAF_TEST_ROLE": RLS_ROLE,
            }
        )
        subprocess.run(
            [sys.executable, "-c", script],
            check=True,
            capture_output=True,
            text=True,
            timeout=30,
            env=env,
        )

        with postgres_workflow_checkpoint(
            DSN,
            tenant_id=tenant_b,
            workflow_run_id=run_id,
            role=RLS_ROLE,
        ):
            raise AssertionError("A tenant must not open another tenant's workflow run.")
    except ValueError as exc:
        assert "not available" in str(exc) or "not found" in str(exc)
    finally:
        with psycopg.connect(DSN, autocommit=True) as conn:
            conn.execute(
                "DELETE FROM naf_workflow_runs WHERE tenant_id = %s AND id = %s",
                (tenant_a, run_id),
            )

    with psycopg.connect(DSN, autocommit=True) as conn:
        conn.execute("SET ROLE naf_workflow_rls_test")
        conn.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_b,))
        assert conn.execute(
            "SELECT count(*) FROM checkpoints WHERE thread_id = %s",
            (run_id,),
        ).fetchone()[0] == 0
        with pytest.raises(InsufficientPrivilege):
            conn.execute("SELECT v FROM checkpoint_migrations")
