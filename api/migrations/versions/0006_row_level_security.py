"""Migration slice 0006 — Row-Level Security policies.

ARCHITECTURE NOTE: Per BRD/FSD §4.2, RLS MUST be applied to
high-value tables. This migration:

1. Enables RLS on `inventory_ledger`, `inventory_balances`,
   `sales_invoices`, `purchase_invoices`, `users`,
   `tenant_memberships`, `audit_events`, `payments`.
2. Defines policies that filter by `tenant_id` and
   `location_id` using the session GUCs set by `tenant_session`.

The implementation must:

- Define role names (`app_user`, `app_admin`, `migrator`).
- Test that policies block cross-tenant reads.
- Performance-test that index choices still support RLS.

The skeleton intentionally does not write DDL here because RLS
policies must be validated against the actual queries used by
the application.
"""

from alembic import op

revision = "0006_row_level_security"
down_revision = "0005_billing_compliance_files_audit_outbox"
branch_labels = None
depends_on = None


def upgrade() -> None:
    """Enable RLS on high-value tables (see docstring above).

    TODO(implementation): define app roles and RLS policies that read
    the session GUCs set by `tenant_session`, then validate against
    real queries. This placeholder is a no-op so `alembic upgrade head`
    completes; the dev bootstrap uses `Base.metadata.create_all`.
    """
    pass


def downgrade() -> None:
    pass
