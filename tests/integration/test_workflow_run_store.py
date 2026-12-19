"""Postgres workflow ledger persistence and restricted-role RLS integration tests."""

from __future__ import annotations

import os
import uuid
from datetime import UTC, datetime

import psycopg
import pytest
from alembic import command
from alembic.config import Config
from naf_sdk.contracts import WorkflowRun, WorkflowRunStatus, WorkflowStepRun
from naf_sdk.runtime.persistence import PostgresWorkflowRunStore

pytestmark = pytest.mark.integration
DSN = os.environ.get("NAF_DATABASE_URL", "postgresql://naf:naf@localhost:5432/naf")
RLS_ROLE = "naf_workflow_rls_test"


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
        conn.execute("GRANT SELECT, INSERT, UPDATE ON naf_workflow_runs TO naf_workflow_rls_test")
        conn.execute(
            """
            GRANT SELECT, INSERT, UPDATE
            ON naf_workflow_step_runs TO naf_workflow_rls_test
            """
        )
        conn.execute("GRANT SELECT ON naf_workflow_runs TO naf_workflow_rls_test")
        conn.execute(
            """
            GRANT SELECT, INSERT, UPDATE, DELETE
            ON checkpoints, checkpoint_blobs, checkpoint_writes
            TO naf_workflow_rls_test
            """
        )


def test_postgres_workflow_run_step_roundtrip_and_tenant_rls(services_up: bool) -> None:
    _migrate_database()
    _ensure_rls_role(DSN)

    tenant_a = f"workflow-a-{uuid.uuid4().hex[:8]}"
    tenant_b = f"workflow-b-{uuid.uuid4().hex[:8]}"
    run_id = f"run-{uuid.uuid4().hex}"
    step_run_id = f"step-run-{uuid.uuid4().hex}"
    at = datetime(2026, 12, 19, 1, 0, tzinfo=UTC)
    run = WorkflowRun(
        id=run_id,
        workflow_id="workflow-integration",
        status=WorkflowRunStatus.RUNNING,
        started_at=at,
    )
    step_run = WorkflowStepRun(
        id=step_run_id,
        workflow_run_id=run_id,
        step_id="step-integration",
        status=WorkflowRunStatus.RUNNING,
        attempt=1,
        started_at=at,
        checkpoint_ref=run_id,
    )

    store_a = PostgresWorkflowRunStore(DSN, tenant_id=tenant_a, role=RLS_ROLE)
    store_b = PostgresWorkflowRunStore(DSN, tenant_id=tenant_b, role=RLS_ROLE)

    try:
        assert store_a.save_run(run) == run
        assert store_a.save_step_run(step_run) == step_run
        assert store_a.get_run(run_id) == run
        assert store_a.get_step_run(step_run_id) == step_run
        assert store_a.list_step_runs(run_id) == (step_run,)

        assert store_b.get_run(run_id) is None
        assert store_b.get_step_run(step_run_id) is None
        assert store_b.list_step_runs(run_id) == ()

        with psycopg.connect(DSN, autocommit=True) as conn:
            conn.execute("SET ROLE naf_workflow_rls_test")
            conn.execute(
                "SELECT set_config('app.tenant_id', %s, false)",
                (tenant_b,),
            )
            run_row = conn.execute(
                "SELECT count(*) FROM naf_workflow_runs WHERE id = %s",
                (run_id,),
            ).fetchone()
            step_row = conn.execute(
                "SELECT count(*) FROM naf_workflow_step_runs WHERE id = %s",
                (step_run_id,),
            ).fetchone()
            assert run_row is not None
            assert step_row is not None
            assert run_row[0] == 0
            assert step_row[0] == 0
    finally:
        with psycopg.connect(DSN, autocommit=True) as conn:
            conn.execute(
                "DELETE FROM naf_workflow_runs WHERE tenant_id = %s AND id = %s",
                (tenant_a, run_id),
            )
