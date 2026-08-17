"""Migration slice 0004 — procurement, sales, POS.

ARCHITECTURE NOTE: Creates all tables from BRD/FSD §11.5, §11.6,
§11.6.1 (tax), §11.7 (without billing), and POS tables.

Ordering is dependency-driven. Document this carefully.
"""

from alembic import op

revision = "0004_procurement_sales_pos"
down_revision = "0003_inventory_ledger_partitioned"
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Create procurement, sales, and POS tables per BRD/FSD §11.5/11.6.

    TODO(implementation): generate DDL via autogenerate against a
    running PostgreSQL. This placeholder is a no-op so `alembic
    upgrade head` completes; the dev bootstrap uses
    `Base.metadata.create_all` instead.
    """
    pass


def downgrade() -> None:
    pass
