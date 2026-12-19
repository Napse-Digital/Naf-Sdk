"""Add tenant-scoped workflow run and step-run ledger tables.

Revision ID: 0005
Revises: 0004
Create Date: 2026-12-19
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0005"
down_revision: str | None = "0004"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "naf_workflow_runs",
        sa.Column("id", sa.Text(), primary_key=True),
        sa.Column("tenant_id", sa.Text(), nullable=False),
        sa.Column("workflow_id", sa.Text(), nullable=False),
        sa.Column("status", sa.Text(), nullable=False),
        sa.Column("current_step_id", sa.Text(), nullable=True),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("output", sa.JSON(), nullable=False, server_default=sa.text("'{}'::json")),
        sa.Column("error", sa.JSON(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.UniqueConstraint("tenant_id", "id", name="uq_naf_workflow_runs_tenant_id"),
    )
    op.create_index(
        "ix_naf_workflow_runs_tenant_workflow_started",
        "naf_workflow_runs",
        ("tenant_id", "workflow_id", "started_at"),
    )
    op.create_index(
        "ix_naf_workflow_runs_tenant_status_updated",
        "naf_workflow_runs",
        ("tenant_id", "status", "updated_at"),
    )

    op.create_table(
        "naf_workflow_step_runs",
        sa.Column("id", sa.Text(), primary_key=True),
        sa.Column("tenant_id", sa.Text(), nullable=False),
        sa.Column("workflow_run_id", sa.Text(), nullable=False),
        sa.Column("step_id", sa.Text(), nullable=False),
        sa.Column("status", sa.Text(), nullable=False),
        sa.Column("attempt", sa.Integer(), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("finished_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("output", sa.JSON(), nullable=True),
        sa.Column("error", sa.JSON(), nullable=True),
        sa.Column("checkpoint_ref", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
        sa.CheckConstraint("attempt >= 1", name="ck_naf_workflow_step_runs_attempt_positive"),
        sa.ForeignKeyConstraint(
            ["tenant_id", "workflow_run_id"],
            ["naf_workflow_runs.tenant_id", "naf_workflow_runs.id"],
            name="fk_naf_workflow_step_runs_parent",
            ondelete="CASCADE",
        ),
        sa.UniqueConstraint(
            "tenant_id",
            "workflow_run_id",
            "step_id",
            "attempt",
            name="uq_naf_workflow_step_runs_attempt",
        ),
    )
    op.create_index(
        "ix_naf_workflow_step_runs_tenant_run_step",
        "naf_workflow_step_runs",
        ("tenant_id", "workflow_run_id", "step_id", "attempt"),
    )

    for table in ("naf_workflow_runs", "naf_workflow_step_runs"):
        op.execute(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY")
        op.execute(f"ALTER TABLE {table} FORCE ROW LEVEL SECURITY")
        op.execute(
            f"""
            CREATE POLICY tenant_isolation ON {table}
            USING (tenant_id = current_setting('app.tenant_id', true))
            WITH CHECK (tenant_id = current_setting('app.tenant_id', true))
            """
        )


def downgrade() -> None:
    for table in ("naf_workflow_step_runs", "naf_workflow_runs"):
        op.execute(f"DROP POLICY IF EXISTS tenant_isolation ON {table}")
        op.execute(f"ALTER TABLE {table} NO FORCE ROW LEVEL SECURITY")
        op.execute(f"ALTER TABLE {table} DISABLE ROW LEVEL SECURITY")

    op.drop_index(
        "ix_naf_workflow_step_runs_tenant_run_step",
        table_name="naf_workflow_step_runs",
    )
    op.drop_table("naf_workflow_step_runs")
    op.drop_index(
        "ix_naf_workflow_runs_tenant_status_updated",
        table_name="naf_workflow_runs",
    )
    op.drop_index(
        "ix_naf_workflow_runs_tenant_workflow_started",
        table_name="naf_workflow_runs",
    )
    op.drop_table("naf_workflow_runs")
