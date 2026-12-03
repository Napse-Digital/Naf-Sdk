"""Add tenant-scoped relational audit events.

Revision ID: 0004
Revises: 0003
Create Date: 2026-12-03
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0004"
down_revision: str | None = "0003"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "naf_events",
        sa.Column("id", sa.Text(), primary_key=True),
        sa.Column("tenant_id", sa.Text(), nullable=False),
        sa.Column("event_type", sa.Text(), nullable=False),
        sa.Column("subject_id", sa.Text(), nullable=False),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("payload", sa.JSON(), nullable=False),
        sa.Column("correlation_id", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
    )
    op.create_index("ix_naf_events_tenant_created", "naf_events", ("tenant_id", "created_at"))
    op.create_index(
        "ix_naf_events_tenant_type_created",
        "naf_events",
        ("tenant_id", "event_type", "created_at"),
    )
    op.create_index(
        "ix_naf_events_tenant_subject",
        "naf_events",
        ("tenant_id", "subject_id"),
    )
    op.execute("ALTER TABLE naf_events ENABLE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE naf_events FORCE ROW LEVEL SECURITY")
    op.execute(
        """
        CREATE POLICY tenant_isolation ON naf_events
        USING (tenant_id = current_setting('app.tenant_id', true))
        WITH CHECK (tenant_id = current_setting('app.tenant_id', true))
        """
    )


def downgrade() -> None:
    op.execute("DROP POLICY IF EXISTS tenant_isolation ON naf_events")
    op.execute("ALTER TABLE naf_events NO FORCE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE naf_events DISABLE ROW LEVEL SECURITY")
    op.drop_index("ix_naf_events_tenant_subject", table_name="naf_events")
    op.drop_index("ix_naf_events_tenant_type_created", table_name="naf_events")
    op.drop_index("ix_naf_events_tenant_created", table_name="naf_events")
    op.drop_table("naf_events")
