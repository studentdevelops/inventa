"""Migration slice 0005 — billing, entitlements, compliance, files, audit, outbox.

ARCHITECTURE NOTE: Creates BRD/FSD §11.7 (billing), §11.8 (audit),
§11.9 (outbox, offline sync, webhooks).
"""

from alembic import op

revision = "0005_billing_compliance_files_audit_outbox"
down_revision = "0004_procurement_sales_pos"
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Create billing, compliance, files, audit and outbox tables
    (BRD/FSD §11.7, §11.8, §11.9).

    TODO(implementation): generate DDL via autogenerate against a
    running PostgreSQL. This placeholder is a no-op so `alembic
    upgrade head` completes; the dev bootstrap uses
    `Base.metadata.create_all` instead.
    """
    pass


def downgrade() -> None:
    pass
