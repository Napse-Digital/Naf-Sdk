"""Add canonical memory items table.

Revision ID: 0002
Revises: 0001
Create Date: 2026-06-07
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0002"
down_revision: str | None = "0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "naf_memory_items",
        sa.Column("id", sa.Text(), primary_key=True),
        sa.Column("tenant_id", sa.Text(), nullable=False),
        sa.Column("repo_id", sa.Text(), nullable=False),
        sa.Column("kind", sa.Text(), nullable=False),
        sa.Column("status", sa.Text(), nullable=False),
        sa.Column("agent_scope", sa.Text(), nullable=False),
        sa.Column("source_path", sa.Text(), nullable=True),
        sa.Column("source_hash", sa.Text(), nullable=True),
        sa.Column("payload", sa.JSON(), nullable=False),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
    )
    op.create_index(
        "ix_naf_memory_items_tenant_repo",
        "naf_memory_items",
        ("tenant_id", "repo_id"),
    )
    op.create_index("ix_naf_memory_items_kind", "naf_memory_items", ("kind",))
    op.create_index("ix_naf_memory_items_status", "naf_memory_items", ("status",))
    op.create_index(
        "ix_naf_memory_items_source_path",
        "naf_memory_items",
        ("source_path",),
    )


def downgrade() -> None:
    op.drop_index("ix_naf_memory_items_source_path", table_name="naf_memory_items")
    op.drop_index("ix_naf_memory_items_status", table_name="naf_memory_items")
    op.drop_index("ix_naf_memory_items_kind", table_name="naf_memory_items")
    op.drop_index("ix_naf_memory_items_tenant_repo", table_name="naf_memory_items")
    op.drop_table("naf_memory_items")
