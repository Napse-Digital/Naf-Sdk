"""Tenant-bound in-memory and PostgreSQL persistence for workflow runs."""

from __future__ import annotations

import json
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any, Protocol

import psycopg
from psycopg import Connection, sql

from naf_sdk.contracts import WorkflowRun, WorkflowStepRun


def _json_payload(value: dict[str, object] | None) -> str | None:
    if value is None:
        return None
    return json.dumps(value, ensure_ascii=False, allow_nan=False)


def _loaded_payload(value: object) -> dict[str, object] | None:
    if value is None:
        return None
    if isinstance(value, str):
        loaded = json.loads(value)
    else:
        loaded = value
    if not isinstance(loaded, dict):
        raise ValueError("Persisted workflow payload must be a JSON object.")
    return loaded


def _run_from_row(row: tuple[Any, ...]) -> WorkflowRun:
    return WorkflowRun.model_validate(
        {
            "id": row[0],
            "workflow_id": row[1],
            "status": row[2],
            "current_step_id": row[3],
            "started_at": row[4],
            "finished_at": row[5],
            "output": _loaded_payload(row[6]) or {},
            "error": _loaded_payload(row[7]),
        }
    )


def _step_run_from_row(row: tuple[Any, ...]) -> WorkflowStepRun:
    return WorkflowStepRun.model_validate(
        {
            "id": row[0],
            "workflow_run_id": row[1],
            "step_id": row[2],
            "status": row[3],
            "attempt": row[4],
            "started_at": row[5],
            "finished_at": row[6],
            "output": _loaded_payload(row[7]),
            "error": _loaded_payload(row[8]),
            "checkpoint_ref": row[9],
        }
    )


class WorkflowRunStore(Protocol):
    """Persistence contract for tenant-bound workflow run and step state."""

    def save_run(self, run: WorkflowRun) -> WorkflowRun: ...

    def get_run(self, run_id: str) -> WorkflowRun | None: ...

    def save_step_run(self, step_run: WorkflowStepRun) -> WorkflowStepRun: ...

    def get_step_run(self, step_run_id: str) -> WorkflowStepRun | None: ...

    def list_step_runs(self, workflow_run_id: str) -> tuple[WorkflowStepRun, ...]: ...


class InMemoryWorkflowRunStore:
    """Deterministic store for a single tenant's workflow-run state."""

    def __init__(self, *, tenant_id: str) -> None:
        if not tenant_id.strip():
            raise ValueError("WorkflowRunStore requires a non-empty tenant_id.")
        self.tenant_id = tenant_id
        self._runs: dict[str, WorkflowRun] = {}
        self._step_runs: dict[str, WorkflowStepRun] = {}
        self._attempt_ids: dict[tuple[str, str, int], str] = {}

    def save_run(
        self,
        run: WorkflowRun,
        *,
        connection: Connection[Any] | None = None,
    ) -> WorkflowRun:
        """Insert/update a run, optionally inside a caller-owned transaction."""

        if connection is None:
            with self.transaction() as transaction:
                return self.save_run(run, connection=transaction)

        statement = """
            INSERT INTO naf_workflow_runs
              (id, tenant_id, workflow_id, status, current_step_id,
               started_at, finished_at, output, error)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s::json, %s::json)
            ON CONFLICT (id) DO UPDATE SET
              workflow_id = EXCLUDED.workflow_id,
              status = EXCLUDED.status,
              current_step_id = EXCLUDED.current_step_id,
              started_at = EXCLUDED.started_at,
              finished_at = EXCLUDED.finished_at,
              output = EXCLUDED.output,
              error = EXCLUDED.error,
              updated_at = now()
            WHERE naf_workflow_runs.tenant_id = EXCLUDED.tenant_id
            RETURNING id, workflow_id, status, current_step_id,
                      started_at, finished_at, output, error
        """
        row = connection.execute(
            statement,
            (
                run.id,
                self.tenant_id,
                run.workflow_id,
                run.status.value,
                run.current_step_id,
                run.started_at,
                run.finished_at,
                _json_payload(run.output),
                _json_payload(run.error),
            ),
        ).fetchone()
        if row is None:
            raise ValueError("Workflow run identity is not available to this tenant.")
        return _run_from_row(row)

    def get_run(self, run_id: str) -> WorkflowRun | None:
        return self._runs.get(run_id)

    def save_step_run(
        self,
        step_run: WorkflowStepRun,
        *,
        connection: Connection[Any] | None = None,
    ) -> WorkflowStepRun:
        """Insert/update a step attempt, optionally in a caller-owned transaction."""

        if connection is None:
            with self.transaction() as transaction:
                return self.save_step_run(step_run, connection=transaction)

        statement = """
            INSERT INTO naf_workflow_step_runs
              (id, tenant_id, workflow_run_id, step_id, status, attempt,
               started_at, finished_at, output, error, checkpoint_ref)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s::json, %s::json, %s)
            ON CONFLICT (id) DO UPDATE SET
              status = EXCLUDED.status,
              started_at = EXCLUDED.started_at,
              finished_at = EXCLUDED.finished_at,
              output = EXCLUDED.output,
              error = EXCLUDED.error,
              checkpoint_ref = EXCLUDED.checkpoint_ref,
              updated_at = now()
            WHERE naf_workflow_step_runs.tenant_id = EXCLUDED.tenant_id
              AND naf_workflow_step_runs.workflow_run_id = EXCLUDED.workflow_run_id
              AND naf_workflow_step_runs.step_id = EXCLUDED.step_id
              AND naf_workflow_step_runs.attempt = EXCLUDED.attempt
            RETURNING id, workflow_run_id, step_id, status, attempt,
                      started_at, finished_at, output, error, checkpoint_ref
        """
        try:
            row = connection.execute(
                statement,
                (
                    step_run.id,
                    self.tenant_id,
                    step_run.workflow_run_id,
                    step_run.step_id,
                    step_run.status.value,
                    step_run.attempt,
                    step_run.started_at,
                    step_run.finished_at,
                    _json_payload(step_run.output),
                    _json_payload(step_run.error),
                    step_run.checkpoint_ref,
                ),
            ).fetchone()
        except psycopg.errors.ForeignKeyViolation as exc:
            raise ValueError("A parent workflow run must exist before saving a step run.") from exc
        except psycopg.errors.UniqueViolation as exc:
            raise ValueError(
                "A step attempt with this workflow, step, and attempt already exists."
            ) from exc
        if row is None:
            raise ValueError("Step-run identity is not available to this tenant.")
        return _step_run_from_row(row)

    def get_step_run(self, step_run_id: str) -> WorkflowStepRun | None:
        return self._step_runs.get(step_run_id)

    def list_step_runs(self, workflow_run_id: str) -> tuple[WorkflowStepRun, ...]:
        if workflow_run_id not in self._runs:
            return ()
        step_runs = (
            step_run
            for step_run in self._step_runs.values()
            if step_run.workflow_run_id == workflow_run_id
        )
        return tuple(sorted(step_runs, key=lambda item: (item.step_id, item.attempt, item.id)))


class PostgresWorkflowRunStore:
    """PostgreSQL workflow ledger with tenant context and RLS defense in depth.

    Schema and row-level security are managed by the NAF Alembic migrations.
    Tenant identity is supplied by the authenticated runtime boundary and is
    never read from WorkflowRun or WorkflowStepRun payloads.
    """

    def __init__(
        self,
        dsn: str,
        *,
        tenant_id: str,
        role: str | None = None,
    ) -> None:
        if not dsn.strip() or not tenant_id.strip():
            raise ValueError("PostgresWorkflowRunStore requires a DSN and tenant_id.")
        self.dsn = dsn
        self.tenant_id = tenant_id
        self.role = role

    def _connect(self):
        connection = psycopg.connect(self.dsn)
        if self.role is not None:
            connection.execute(sql.SQL("SET ROLE {}").format(sql.Identifier(self.role)))
        connection.execute(
            "SELECT set_config('app.tenant_id', %s, false)",
            (self.tenant_id,),
        )
        return connection

    @contextmanager
    def transaction(self) -> Iterator[Connection[Any]]:
        """Open one tenant-bound transaction for atomic ledger and event writes."""

        with self._connect() as connection:
            yield connection

    def save_run(self, run: WorkflowRun) -> WorkflowRun:
        statement = """
            INSERT INTO naf_workflow_runs
              (id, tenant_id, workflow_id, status, current_step_id,
               started_at, finished_at, output, error)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s::json, %s::json)
            ON CONFLICT (id) DO UPDATE SET
              workflow_id = EXCLUDED.workflow_id,
              status = EXCLUDED.status,
              current_step_id = EXCLUDED.current_step_id,
              started_at = EXCLUDED.started_at,
              finished_at = EXCLUDED.finished_at,
              output = EXCLUDED.output,
              error = EXCLUDED.error,
              updated_at = now()
            WHERE naf_workflow_runs.tenant_id = EXCLUDED.tenant_id
            RETURNING id, workflow_id, status, current_step_id,
                      started_at, finished_at, output, error
        """
        with self._connect() as connection:
            row = connection.execute(
                statement,
                (
                    run.id,
                    self.tenant_id,
                    run.workflow_id,
                    run.status.value,
                    run.current_step_id,
                    run.started_at,
                    run.finished_at,
                    _json_payload(run.output),
                    _json_payload(run.error),
                ),
            ).fetchone()
        if row is None:
            raise ValueError("Workflow run identity is not available to this tenant.")
        return _run_from_row(row)

    def get_run(self, run_id: str) -> WorkflowRun | None:
        with self._connect() as connection:
            row = connection.execute(
                """
                SELECT id, workflow_id, status, current_step_id,
                       started_at, finished_at, output, error
                FROM naf_workflow_runs
                WHERE id = %s AND tenant_id = %s
                """,
                (run_id, self.tenant_id),
            ).fetchone()
        return None if row is None else _run_from_row(row)

    def save_step_run(self, step_run: WorkflowStepRun) -> WorkflowStepRun:
        statement = """
            INSERT INTO naf_workflow_step_runs
              (id, tenant_id, workflow_run_id, step_id, status, attempt,
               started_at, finished_at, output, error, checkpoint_ref)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s::json, %s::json, %s)
            ON CONFLICT (id) DO UPDATE SET
              status = EXCLUDED.status,
              started_at = EXCLUDED.started_at,
              finished_at = EXCLUDED.finished_at,
              output = EXCLUDED.output,
              error = EXCLUDED.error,
              checkpoint_ref = EXCLUDED.checkpoint_ref,
              updated_at = now()
            WHERE naf_workflow_step_runs.tenant_id = EXCLUDED.tenant_id
              AND naf_workflow_step_runs.workflow_run_id = EXCLUDED.workflow_run_id
              AND naf_workflow_step_runs.step_id = EXCLUDED.step_id
              AND naf_workflow_step_runs.attempt = EXCLUDED.attempt
            RETURNING id, workflow_run_id, step_id, status, attempt,
                      started_at, finished_at, output, error, checkpoint_ref
        """
        try:
            with self._connect() as connection:
                row = connection.execute(
                    statement,
                    (
                        step_run.id,
                        self.tenant_id,
                        step_run.workflow_run_id,
                        step_run.step_id,
                        step_run.status.value,
                        step_run.attempt,
                        step_run.started_at,
                        step_run.finished_at,
                        _json_payload(step_run.output),
                        _json_payload(step_run.error),
                        step_run.checkpoint_ref,
                    ),
                ).fetchone()
        except psycopg.errors.ForeignKeyViolation as exc:
            raise ValueError("A parent workflow run must exist before saving a step run.") from exc
        except psycopg.errors.UniqueViolation as exc:
            raise ValueError(
                "A step attempt with this workflow, step, and attempt already exists."
            ) from exc
        if row is None:
            raise ValueError("Step-run identity is not available to this tenant.")
        return _step_run_from_row(row)

    def get_step_run(self, step_run_id: str) -> WorkflowStepRun | None:
        with self._connect() as connection:
            row = connection.execute(
                """
                SELECT id, workflow_run_id, step_id, status, attempt,
                       started_at, finished_at, output, error, checkpoint_ref
                FROM naf_workflow_step_runs
                WHERE id = %s AND tenant_id = %s
                """,
                (step_run_id, self.tenant_id),
            ).fetchone()
        return None if row is None else _step_run_from_row(row)

    def list_step_runs(self, workflow_run_id: str) -> tuple[WorkflowStepRun, ...]:
        with self._connect() as connection:
            rows = connection.execute(
                """
                SELECT id, workflow_run_id, step_id, status, attempt,
                       started_at, finished_at, output, error, checkpoint_ref
                FROM naf_workflow_step_runs
                WHERE workflow_run_id = %s AND tenant_id = %s
                ORDER BY step_id, attempt, id
                """,
                (workflow_run_id, self.tenant_id),
            ).fetchall()
        return tuple(_step_run_from_row(row) for row in rows)
