"""Enable Row Level Security and tenant isolation on memory items.

Revision ID: 0003
Revises: 0002
Create Date: 2026-06-09
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0003"
down_revision: str | None = "0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute("ALTER TABLE naf_memory_items ENABLE ROW LEVEL SECURITY")
    # FORCE so the owning role (the app role) is also subject to the policy.
    op.execute("ALTER TABLE naf_memory_items FORCE ROW LEVEL SECURITY")
    op.execute(
        """
        CREATE POLICY tenant_isolation ON naf_memory_items
        USING (tenant_id = current_setting('app.tenant_id', true))
        WITH CHECK (tenant_id = current_setting('app.tenant_id', true))
        """
    )


def downgrade() -> None:
    op.execute("DROP POLICY IF EXISTS tenant_isolation ON naf_memory_items")
    op.execute("ALTER TABLE naf_memory_items NO FORCE ROW LEVEL SECURITY")
    op.execute("ALTER TABLE naf_memory_items DISABLE ROW LEVEL SECURITY")
