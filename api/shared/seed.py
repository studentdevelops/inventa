"""Seed data shared by the migration and the dev bootstrap.

ARCHITECTURE NOTE: The system domains, permission catalog, and system
roles are part of the platform baseline. They are seeded by migration
0001 for production and re-seeded idempotently by `bootstrap.py` for
development. Keep this module free of imports so both the migration
and the bootstrap can use it without cycles.
"""

SYSTEM_DOMAINS = [
    {"id": 1, "code": "retail", "name": "Retail"},
    {"id": 2, "code": "wholesale", "name": "Wholesale"},
    {"id": 3, "code": "producer", "name": "Producer"},
]

PERMISSIONS = [
    ("tenants.create", "Create tenants"),
    ("organization.locations.create", "Create locations"),
    ("organization.locations.update", "Update locations"),
    ("identity.users.create", "Create users"),
    ("identity.memberships.create", "Add users to tenants"),
    ("identity.roles.create", "Create roles"),
    ("identity.roles.assign", "Assign roles"),
    ("catalog.items.create", "Create items"),
    ("catalog.items.update", "Update items"),
    ("catalog.items.delete", "Archive items"),
    ("inventory.stock.read", "Read stock"),
    ("inventory.receipts.create", "Receive stock"),
    ("inventory.adjustments.create", "Adjust stock"),
    ("inventory.adjustments.approve", "Approve adjustments"),
    ("inventory.counts.create", "Create cycle counts"),
    ("inventory.transfers.create", "Create transfers"),
    ("inventory.transfers.dispatch", "Dispatch transfers"),
    ("inventory.transfers.receive", "Receive transfers"),
    ("inventory.transformations.execute", "Execute transformations"),
    ("procurement.suppliers.create", "Create suppliers"),
    ("procurement.orders.create", "Create purchase orders"),
    ("procurement.orders.approve", "Approve purchase orders"),
    ("procurement.orders.receive", "Receive purchase orders"),
    ("procurement.invoices.review", "Review purchase invoices"),
    ("procurement.invoices.post", "Post purchase invoices"),
    ("sales.customers.create", "Create customers"),
    ("sales.invoices.create", "Create sales invoices"),
    ("sales.invoices.post", "Post sales invoices"),
    ("sales.invoices.void", "Void sales invoices"),
    ("sales.returns.create", "Create sales returns"),
    ("sales.payments.record", "Record payments"),
    ("pos.registers.create", "Create POS registers"),
    ("pos.sessions.open", "Open POS sessions"),
    ("pos.sessions.close", "Close POS sessions"),
    ("pos.offline.resolve", "Resolve offline sync conflicts"),
    ("replenishment.policies.manage", "Manage replenishment policies"),
    ("replenishment.suggestions.approve", "Approve reorder suggestions"),
    ("fulfillment.pick.manage", "Manage pick waves"),
    ("fulfillment.shipments.manage", "Manage shipments"),
    ("billing.subscription.read", "Read subscription"),
    ("billing.upgrade.execute", "Execute plan upgrades"),
    ("compliance.tax.manage", "Manage tax registrations"),
    ("compliance.einvoice.submit", "Submit e-invoices"),
    ("compliance.transport.manage", "Manage transport compliance"),
    ("webhooks.manage", "Manage webhook subscriptions"),
    ("reports.read", "Read reports"),
    ("audit.read", "Read audit trail"),
]

_ALL_PERMISSION_CODES = [code for code, _ in PERMISSIONS]

ADMIN_PERMISSION_CODES = [
    "organization.locations.create",
    "organization.locations.update",
    "identity.users.create",
    "identity.memberships.create",
    "identity.roles.create",
    "identity.roles.assign",
    "catalog.items.create",
    "catalog.items.update",
    "inventory.stock.read",
    "inventory.receipts.create",
    "inventory.adjustments.create",
    "inventory.adjustments.approve",
    "inventory.counts.create",
    "inventory.transfers.create",
    "inventory.transfers.dispatch",
    "inventory.transfers.receive",
    "procurement.suppliers.create",
    "procurement.orders.create",
    "procurement.orders.approve",
    "procurement.orders.receive",
    "procurement.invoices.review",
    "procurement.invoices.post",
    "sales.customers.create",
    "sales.invoices.create",
    "sales.invoices.post",
    "sales.invoices.void",
    "sales.returns.create",
    "sales.payments.record",
    "pos.registers.create",
    "pos.sessions.open",
    "pos.sessions.close",
    "pos.offline.resolve",
    "replenishment.policies.manage",
    "replenishment.suggestions.approve",
    "fulfillment.pick.manage",
    "fulfillment.shipments.manage",
    "billing.subscription.read",
    "billing.upgrade.execute",
    "compliance.tax.manage",
    "compliance.einvoice.submit",
    "compliance.transport.manage",
    "webhooks.manage",
    "reports.read",
    "audit.read",
]

CASHIER_PERMISSION_CODES = [
    "inventory.stock.read",
    "sales.invoices.create",
    "sales.invoices.post",
    "pos.sessions.open",
    "pos.sessions.close",
]

AUDITOR_PERMISSION_CODES = ["inventory.stock.read", "reports.read", "audit.read"]


def system_roles():
    """Return the system role definitions as a list of dicts with
    placeholder ids (filled by the caller)."""
    import uuid

    return [
        {
            "id": uuid.uuid4(),
            "code": "OWNER",
            "name": "Tenant Owner",
            "permissions": list(_ALL_PERMISSION_CODES),
        },
        {
            "id": uuid.uuid4(),
            "code": "ADMIN",
            "name": "Business Admin",
            "permissions": list(ADMIN_PERMISSION_CODES),
        },
        {
            "id": uuid.uuid4(),
            "code": "AUDITOR",
            "name": "Auditor / Read Only",
            "permissions": list(AUDITOR_PERMISSION_CODES),
        },
        {
            "id": uuid.uuid4(),
            "code": "CASHIER",
            "name": "Cashier",
            "permissions": list(CASHIER_PERMISSION_CODES),
        },
    ]