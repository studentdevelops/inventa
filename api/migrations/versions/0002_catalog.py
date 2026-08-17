"""Migration slice 0002 — catalog.

ARCHITECTURE NOTE: Creates UOM catalog, items, item_uoms, barcodes,
categories, and transformation recipes per BRD/FSD §11.3.

Ordering matters: `uom_types` must exist before `items` because
`items.base_uom_id` is a FK to `uom_types`. The migration must
add the FK only after the parent table exists.
"""

from alembic import op

revision = "0002_catalog"
down_revision = "0001_tenancy_identity_organization"
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Create catalog tables (uom_types, items, barcodes, item_uoms,
    categories, transformation recipes) per BRD/FSD §11.3.

    TODO(implementation): generate the DDL via
    `alembic revision --autogenerate` against a running PostgreSQL and
    review ordering (uom_types before items; items before
    item_uoms/uom_conversions). This placeholder is a no-op so
    `alembic upgrade head` completes; the dev bootstrap uses
    `Base.metadata.create_all` instead.
    """
    pass


def downgrade() -> None:
    pass
