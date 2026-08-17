"""Migration slice 0003 — inventory ledger (partitioned).

ARCHITECTURE NOTE: This migration creates the partitioned
inventory_ledger table per BRD/FSD §11.4 and §19.3.1.

The implementation MUST:

1. Create `inventory_lots`, `inventory_serials`.
2. Create the `inventory_ledger` table as a partitioned table:

       CREATE TABLE inventory_ledger (...)
       PARTITION BY RANGE (event_at);

3. Create the initial monthly partitions (e.g. current month,
   next month, next month).
4. Create the `inventory_balances` table.
5. Create the supporting tables:
   - `replenishment_policies`
   - `reorder_suggestions`
   - `pick_waves`, `pick_tasks`, `shipments`
   - `transformation_orders`, `transformation_order_lines`
   - `stock_transfers`

The implementing team must decide the partition windows and
schedule an automated partition-creation job.
"""

from alembic import op

revision = "0003_inventory_ledger_partitioned"
down_revision = "0002_catalog"
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Create inventory tables and the range-partitioned ledger.

    TODO(implementation): generate DDL via autogenerate, then convert
    `inventory_ledger` to `PARTITION BY RANGE (event_at)` with initial
    monthly partitions (see docstring above). This placeholder is a
    no-op so `alembic upgrade head` completes; the dev bootstrap uses
    `Base.metadata.create_all` instead.
    """
    pass


def downgrade() -> None:
    pass
