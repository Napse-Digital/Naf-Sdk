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
from alembic import command
from alembic.config import Config
from langgraph.graph import END, START, StateGraph
from psycopg.errors import InsufficientPrivilege
from naf_sdk.contracts import WorkflowRun, WorkflowRunStatus
from naf_sdk.runtime.checkpoint import postgres_workflow_checkpoint
from naf_sdk.runtime.persistence import PostgresWorkflowRunStore

pytestmark = pytest.mark.integration
DSN = os.environ.get("NAF_DATABASE_URL", "postgresql://naf:naf@localhost:5432/naf")
RLS_ROLE = "naf_workflow_rls_test"


class CounterState(TypedDict):
    count: int


def _migrate_database() -> None:
    config = Config("infra/migrations/alembic.ini")
    url = DSN.replace("postgresql://", "postgresql+psycopg://", 1)
    config.set_main_option("sqlalchemy.url", url.replace("%", "%%"))
    command.upgrade(config, "head")


def _ensure_rls_role(dsn: str) -> None:
    with psycopg.connect(dsn, autocommit=True) as conn:
        conn.execute(
            """
            DO $$ BEGIN
              IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'naf_workflow_rls_test') THEN
                CREATE ROLE naf_workflow_rls_test NOSUPERUSER NOBYPASSRLS;
              END IF;
            END $$;
            """
        )
        conn.execute("GRANT USAGE ON SCHEMA public TO naf_workflow_rls_test")
        conn.execute(
            "GRANT SELECT, INSERT, UPDATE ON naf_workflow_runs TO naf_workflow_rls_test"
        )
        conn.execute(
            "GRANT SELECT, INSERT, UPDATE ON naf_workflow_step_runs TO naf_workflow_rls_test"
        )
        conn.execute("GRANT SELECT ON naf_workflow_runs TO naf_workflow_rls_test")
        conn.execute(
            """
            GRANT SELECT, INSERT, UPDATE, DELETE
            ON checkpoints, checkpoint_blobs, checkpoint_writes
            TO naf_workflow_rls_test
            """
        )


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
    _migrate_database()
    _ensure_rls_role(DSN)

    tenant_a = f"checkpoint-a-{uuid.uuid4().hex[:8]}"
    tenant_b = f"checkpoint-b-{uuid.uuid4().hex[:8]}"
    run_id = f"run-{uuid.uuid4().hex}"
    run = WorkflowRun(
        id=run_id,
        workflow_id="workflow-checkpoint-integration",
        status=WorkflowRunStatus.RUNNING,
        started_at=datetime(2026, 12, 19, 2, 0, tzinfo=UTC),
    )
    store_a = PostgresWorkflowRunStore(DSN, tenant_id=tenant_a, role=RLS_ROLE)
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

        # A distinct interpreter, connection and graph instance must recover
        # the state using only the durable run identity and checkpoint tables.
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

        # A different tenant cannot see this thread and cannot write rows for it.
        with psycopg.connect(DSN, autocommit=True) as conn:
            conn.execute("SET ROLE naf_workflow_rls_test")
            conn.execute("SELECT set_config('app.tenant_id', %s, false)", (tenant_b,))
            visible = conn.execute(
                "SELECT count(*) FROM checkpoints WHERE thread_id = %s",
                (run_id,),
            ).fetchone()
            assert visible is not None
            assert visible[0] == 0
            with pytest.raises(InsufficientPrivilege):
                conn.execute(
                    """
                    INSERT INTO checkpoints
                      (thread_id, checkpoint_ns, checkpoint_id, type, checkpoint, metadata)
                    VALUES (%s, '', 'cross-tenant-attempt', 'json', '{}'::jsonb, '{}'::jsonb)
                    """,
                    (run_id,),
                )
            with pytest.raises(InsufficientPrivilege):
                conn.execute("SELECT v FROM checkpoint_migrations")
    finally:
        with psycopg.connect(DSN, autocommit=True) as conn:
            for table in ("checkpoint_writes", "checkpoint_blobs", "checkpoints"):
                conn.execute(
                    f"DELETE FROM {table} WHERE thread_id = %s",
                    (run_id,),
                )
            conn.execute(
                "DELETE FROM naf_workflow_runs WHERE tenant_id = %s AND id = %s",
                (tenant_a, run_id),
            )
