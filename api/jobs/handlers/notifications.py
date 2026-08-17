"""Periodic reconciliation jobs."""

from ...shared.queue import register


@register("audit.low_stock.notify")
async def notify_low_stock(
    tenant_id: str,
    idempotency_key: str,
    payload: dict,
) -> None:
    """Notify users when items cross their reorder threshold.

    TODO(implementation):
    - Walk replenishment policies.
    - Emit `inventory.low_stock` outbox events.
    - Trigger user-facing notifications.
    """
    raise NotImplementedError
