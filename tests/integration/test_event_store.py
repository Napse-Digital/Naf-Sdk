"""Postgres event persistence and tenant RLS integration checks."""

from __future__ import annotations

import os
import uuid

import psycopg
import pytest
from alembic import command
from alembic.config import Config
from naf_sdk.contracts import Event, EventType
from naf_sdk.observability.events import PostgresEventStore

pytestmark = pytest.mark.integration
DSN = os.environ.get("NAF_DATABASE_URL", "postgresql://naf:naf@localhost:5432/naf")
RLS_ROLE = "naf_rls_test"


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
              IF NOT EXISTS (SELECT FROM pg_roles WHERE rolname = 'naf_rls_test') THEN
                CREATE ROLE naf_rls_test NOSUPERUSER;
              END IF;
            END $$;
            """
        )
        conn.execute("GRANT USAGE ON SCHEMA public TO naf_rls_test")
        conn.execute("GRANT SELECT, INSERT ON naf_events TO naf_rls_test")


def test_postgres_event_roundtrip_and_rls_isolation(services_up) -> None:
    _migrate_database()
    _ensure_rls_role(DSN)
    tenant_a = f"audit-a-{uuid.uuid4().hex[:8]}"
    tenant_b = f"audit-b-{uuid.uuid4().hex[:8]}"
    store_a = PostgresEventStore(DSN, tenant_id=tenant_a, role=RLS_ROLE)
    store_b = PostgresEventStore(DSN, tenant_id=tenant_b, role=RLS_ROLE)
    event = Event(
        id=f"evt_{uuid.uuid4().hex}",
        tenant_id=tenant_a,
        event_type=EventType.AUDIT,
        subject_id="integration",
        message="RLS smoke",
    )
    store_a.append(event)
    try:
        assert store_a.list(tenant_a, subject_id="integration") == (event,)
        assert store_b.list(tenant_b, subject_id="integration") == ()
        with pytest.raises(ValueError):
            store_a.append(event.model_copy(update={"tenant_id": tenant_b}))
    finally:
        with psycopg.connect(DSN, autocommit=True) as conn:
            conn.execute("DELETE FROM naf_events WHERE id = %s", (event.id,))
