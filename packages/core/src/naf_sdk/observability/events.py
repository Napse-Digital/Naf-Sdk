"""Tenant-scoped relational event persistence for NAF audit records."""

from __future__ import annotations

import json
import re
from collections.abc import Iterable
from typing import Any, Protocol, cast

import psycopg
from psycopg import sql

from naf_sdk.contracts import Event, EventType


def _query(statement: str) -> Any:
    return cast(Any, statement)


class EventStore(Protocol):
    """Durable event append and tenant-filtered read surface."""

    def append(self, event: Event) -> Event: ...

    def list(
        self,
        tenant_id: str,
        *,
        event_type: EventType | None = None,
        subject_id: str | None = None,
        limit: int = 100,
    ) -> tuple[Event, ...]: ...


class InMemoryEventStore:
    """Deterministic event store for unit tests and isolated fixtures."""

    def __init__(self, events: Iterable[Event] = ()) -> None:
        self._events: dict[str, Event] = {event.id: event for event in events}

    def append(self, event: Event) -> Event:
        if event.id in self._events:
            raise ValueError("Event id already exists.")
        self._events[event.id] = event
        return event

    def list(
        self,
        tenant_id: str,
        *,
        event_type: EventType | None = None,
        subject_id: str | None = None,
        limit: int = 100,
    ) -> tuple[Event, ...]:
        if not tenant_id.strip() or limit < 1:
            raise ValueError("tenant_id must be non-empty and limit must be positive.")
        events = sorted(
            (
                event
                for event in self._events.values()
                if event.tenant_id == tenant_id
                and (event_type is None or event.event_type == event_type)
                and (subject_id is None or event.subject_id == subject_id)
            ),
            key=lambda event: (event.created_at, event.id),
            reverse=True,
        )
        return tuple(events[:limit])


class PostgresEventStore:
    """Postgres source-of-truth Event store with tenant RLS defense in depth.

    Schema and RLS are managed by Alembic migration 0004. This adapter does
    not create tables at runtime or silently bypass a missing migration.
    """

    def __init__(
        self,
        dsn: str,
        *,
        tenant_id: str,
        role: str | None = None,
        table_name: str = "naf_events",
    ) -> None:
        if not dsn.strip() or not tenant_id.strip():
            raise ValueError("PostgresEventStore requires a DSN and tenant_id.")
        if not re.fullmatch(r"[a-z_][a-z0-9_]*", table_name):
            raise ValueError("table_name must be a simple SQL identifier.")
        self.dsn = dsn
        self.tenant_id = tenant_id
        self.role = role
        self.table_name = table_name

    def _connect(self):
        connection = psycopg.connect(self.dsn)
        if self.role is not None:
            connection.execute(sql.SQL("SET ROLE {}").format(sql.Identifier(self.role)))
        connection.execute(
            _query("SELECT set_config('app.tenant_id', %s, false)"),
            (self.tenant_id,),
        )
        return connection

    def append(self, event: Event) -> Event:
        """Append an event in its own transaction."""

        with self._connect() as connection:
            self.append_in_transaction(event, connection)
        return event

    def append_in_transaction(
        self,
        event: Event,
        connection: psycopg.Connection[Any],
    ) -> Event:
        """Append using a caller-owned tenant transaction.

        The caller owns commit/rollback. The connection must have the matching
        `app.tenant_id` configured by the authenticated runtime/store boundary.
        """

        if event.tenant_id != self.tenant_id:
            raise ValueError("Event tenant does not match the store tenant.")
        tenant_row = connection.execute(
            _query("SELECT current_setting('app.tenant_id', true)")
        ).fetchone()
        if tenant_row is None or tenant_row[0] != self.tenant_id:
            raise ValueError("Event transaction tenant does not match the event store.")
        connection.execute(
            _query(
                f"""
                INSERT INTO {self.table_name}
                  (id, tenant_id, event_type, subject_id, message, payload,
                   correlation_id, created_at)
                VALUES (%s, %s, %s, %s, %s, %s::json, %s, %s)
                """
            ),
            (
                event.id,
                event.tenant_id,
                event.event_type.value,
                event.subject_id,
                event.message,
                json.dumps(event.payload, ensure_ascii=False, allow_nan=False),
                event.correlation_id,
                event.created_at,
            ),
        )
        return event

    def list(
        self,
        tenant_id: str,
        *,
        event_type: EventType | None = None,
        subject_id: str | None = None,
        limit: int = 100,
    ) -> tuple[Event, ...]:
        if tenant_id != self.tenant_id:
            raise ValueError("Requested tenant does not match the store tenant.")
        if limit < 1:
            raise ValueError("limit must be positive.")
        where = ["tenant_id = %s"]
        params: list[object] = [tenant_id]
        if event_type is not None:
            where.append("event_type = %s")
            params.append(event_type.value)
        if subject_id is not None:
            where.append("subject_id = %s")
            params.append(subject_id)
        params.append(limit)
        statement = (
            f"SELECT id, tenant_id, event_type, subject_id, message, payload, "
            f"correlation_id, created_at FROM {self.table_name} "
            f"WHERE {' AND '.join(where)} ORDER BY created_at DESC, id DESC LIMIT %s"
        )
        with self._connect() as connection:
            rows = connection.execute(_query(statement), params).fetchall()
        return tuple(
            Event(
                id=row[0],
                tenant_id=row[1],
                event_type=EventType(row[2]),
                subject_id=row[3],
                message=row[4],
                payload=row[5],
                correlation_id=row[6],
                created_at=row[7],
            )
            for row in rows
        )
