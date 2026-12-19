"""Tenant-bound durable LangGraph checkpoint sessions backed by PostgreSQL."""

from __future__ import annotations

from collections.abc import Iterator, Mapping
from contextlib import contextmanager
from dataclasses import dataclass
from typing import Any, cast

import psycopg
from langchain_core.runnables import RunnableConfig
from langgraph.checkpoint.postgres import PostgresSaver
from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer
from psycopg import Connection, sql
from psycopg.rows import DictRow, dict_row
from pydantic import BaseModel

from naf_sdk.runtime.persistence import PostgresWorkflowRunStore


@dataclass(frozen=True, slots=True)
class WorkflowCheckpointSession:
    """Checkpointer and server-derived thread config for one persisted workflow run."""

    saver: PostgresSaver
    config: RunnableConfig


def workflow_checkpoint_config(workflow_run_id: str) -> RunnableConfig:
    """Build checkpoint config from the server-generated WorkflowRun identity."""

    if not workflow_run_id.strip():
        raise ValueError("workflow_run_id must be non-empty.")
    return cast(
        RunnableConfig,
        {"configurable": {"thread_id": workflow_run_id}},
    )


_SENSITIVE_CHECKPOINT_KEY_PARTS = (
    "password",
    "secret",
    "token",
    "authorization",
    "cookie",
    "credential",
    "api_key",
    "private_key",
)


def _validate_checkpoint_payload(value: object, *, seen: set[int] | None = None) -> None:
    """Reject sensitive field names before checkpoint data reaches PostgreSQL."""

    visited = seen if seen is not None else set()
    if value is None or isinstance(value, (str, bytes, bytearray, int, float, bool)):
        return

    identity = id(value)
    if identity in visited:
        return
    visited.add(identity)

    if isinstance(value, BaseModel):
        _validate_checkpoint_payload(value.model_dump(mode="python"), seen=visited)
    elif isinstance(value, Mapping):
        for key, nested in value.items():
            if not isinstance(key, str):
                raise ValueError("Checkpoint payload keys must be strings.")
            if any(part in key.casefold() for part in _SENSITIVE_CHECKPOINT_KEY_PARTS):
                raise ValueError("Checkpoint payload contains a sensitive field name.")
            _validate_checkpoint_payload(nested, seen=visited)
    elif isinstance(value, (list, tuple, set, frozenset)):
        for nested in value:
            _validate_checkpoint_payload(nested, seen=visited)


class SafeWorkflowCheckpointSerializer(JsonPlusSerializer):
    """LangGraph JSONPlus serializer with NAF sensitive-key protection."""

    def __init__(self) -> None:
        super().__init__(allowed_msgpack_modules=None, pickle_fallback=False)

    def dumps_typed(self, obj: Any) -> tuple[str, bytes]:
        _validate_checkpoint_payload(obj)
        return super().dumps_typed(obj)


def _safe_serializer() -> SafeWorkflowCheckpointSerializer:
    """Use safe MessagePack deserialization and reject sensitive checkpoint keys."""

    return SafeWorkflowCheckpointSerializer()


def _checkpoint_connection(dsn: str) -> Connection[DictRow]:
    """Open a Psycopg connection with the row type expected by PostgresSaver."""

    connection = psycopg.connect(
        dsn,
        autocommit=True,
        prepare_threshold=0,
    )
    # Psycopg's overload currently types row_factory as TupleRow even though
    # dict_row is a supported Connection setting; cast only at this adapter edge.
    connection.row_factory = cast(Any, dict_row)
    return cast(Connection[DictRow], connection)


def setup_postgres_checkpoint_schema(dsn: str) -> None:
    """Create or upgrade saver-owned tables using a privileged migration connection.

    Call only from the NAF Alembic migration/administrative bootstrap path.
    The runtime tenant role must not be granted DDL or access to
    checkpoint_migrations.
    """

    if not dsn.strip():
        raise ValueError("A PostgreSQL DSN is required for checkpoint setup.")
    with _checkpoint_connection(dsn) as connection:
        PostgresSaver(connection, serde=_safe_serializer()).setup()


@contextmanager
def postgres_workflow_checkpoint(
    dsn: str,
    *,
    tenant_id: str,
    workflow_run_id: str,
    role: str | None = None,
) -> Iterator[WorkflowCheckpointSession]:
    """Open a tenant-isolated checkpointer for an already persisted workflow run.

    The thread ID is never accepted from an arbitrary graph/client config. It is
    derived from a WorkflowRun visible in the authenticated tenant's ledger.
    """

    if not workflow_run_id.strip():
        raise ValueError("workflow_run_id must be non-empty.")
    run = PostgresWorkflowRunStore(
        dsn,
        tenant_id=tenant_id,
        role=role,
    ).get_run(workflow_run_id)
    if run is None:
        raise ValueError("Workflow run is not available to this tenant.")

    with _checkpoint_connection(dsn) as connection:
        if role is not None:
            connection.execute(sql.SQL("SET ROLE {}").format(sql.Identifier(role)))
        connection.execute(
            "SELECT set_config('app.tenant_id', %s, false)",
            (tenant_id,),
        )
        saver = PostgresSaver(connection, serde=_safe_serializer())
        yield WorkflowCheckpointSession(
            saver=saver,
            config=workflow_checkpoint_config(run.id),
        )
