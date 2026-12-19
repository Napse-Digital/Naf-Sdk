"""Create tenant-isolated LangGraph PostgreSQL checkpoint tables.

Revision ID: 0006
Revises: 0005
Create Date: 2026-12-19
"""

from collections.abc import Sequence

from alembic import op
from sqlalchemy.engine import URL

from naf_sdk.runtime.checkpoint import setup_postgres_checkpoint_schema

revision: str = "0006"
down_revision: str | None = "0005"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

CHECKPOINT_TABLES = ("checkpoints", "checkpoint_blobs", "checkpoint_writes")


def _postgres_dsn() -> str:
    url: URL = op.get_bind().engine.url
    return url.set(drivername="postgresql").render_as_string(hide_password=False)


def upgrade() -> None:
    # The saver owns these tables and its global version table. Setup runs on
    # the migration connection before runtime privileges/RLS are applied.
    setup_postgres_checkpoint_schema(_postgres_dsn())

    for table in CHECKPOINT_TABLES:
        op.execute(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY")
        op.execute(f"ALTER TABLE {table} FORCE ROW LEVEL SECURITY")
        op.execute(
            f"""
            CREATE POLICY workflow_tenant_isolation ON {table}
            USING (
                EXISTS (
                    SELECT 1
                    FROM naf_workflow_runs AS workflow_run
                    WHERE workflow_run.id = thread_id
                      AND workflow_run.tenant_id = current_setting('app.tenant_id', true)
                )
            )
            WITH CHECK (
                EXISTS (
                    SELECT 1
                    FROM naf_workflow_runs AS workflow_run
                    WHERE workflow_run.id = thread_id
                      AND workflow_run.tenant_id = current_setting('app.tenant_id', true)
                )
            )
            """
        )


def downgrade() -> None:
    for table in CHECKPOINT_TABLES:
        op.execute(f"DROP POLICY IF EXISTS workflow_tenant_isolation ON {table}")
        op.execute(f"ALTER TABLE {table} NO FORCE ROW LEVEL SECURITY")
        op.execute(f"ALTER TABLE {table} DISABLE ROW LEVEL SECURITY")

    # Downgrade deliberately drops saver history; it cannot be retained while
    # removing the durable-checkpoint feature and must be backed up beforehand.
    op.execute("DROP TABLE IF EXISTS checkpoint_writes")
    op.execute("DROP TABLE IF EXISTS checkpoint_blobs")
    op.execute("DROP TABLE IF EXISTS checkpoints")
    op.execute("DROP TABLE IF EXISTS checkpoint_migrations")
