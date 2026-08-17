"""Inventory-domain background jobs."""

from ...shared.queue import register


@register("inventory.replenishment.generate")
async def generate_reorder_suggestions(
    tenant_id: str,
    idempotency_key: str,
    payload: dict,
) -> None:
    """Generate draft reorder suggestions.

    TODO(implementation):
    - Walk replenishment policies.
    - Compute demand from the ledger.
    - Compare against (available, on_order, in_transit).
    - Emit `inventory.replenishment.suggested` outbox event.
    """
    raise NotImplementedError


@register("inventory.reconciliation.run")
async def reconcile_inventory(
    tenant_id: str,
    idempotency_key: str,
    payload: dict,
) -> None:
    """Reconcile inventory balances against the ledger.

    TODO(implementation):
    - Sum the ledger for each (location, item) bucket.
    - Compare with `inventory_balances`.
    - Emit a `inventory.reconciliation.drift` outbox event on
      mismatch.
    """
    raise NotImplementedError


@register("inventory.partition.create")
async def create_ledger_partition(
    tenant_id: str,
    idempotency_key: str,
    payload: dict,
) -> None:
    """Create the next month's inventory ledger partition.

    TODO(implementation):
    - Compute the partition range.
    - Run `CREATE TABLE IF NOT EXISTS ... PARTITION OF ...`.
    - Emit a metric for partition row counts.
    """
    raise NotImplementedError
