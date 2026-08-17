"""Compliance / offline-sync jobs."""

from ...shared.queue import register


@register("compliance.e_invoice.retry")
async def retry_e_invoice(
    tenant_id: str,
    idempotency_key: str,
    payload: dict,
) -> None:
    """Retry a failed e-invoice submission.

    TODO(implementation):
    - Use exponential backoff with bounded retries.
    - Move to dead-letter after the policy-defined retry limit.
    - Emit `compliance.e_invoice.retry` outbox event.
    """
    raise NotImplementedError


@register("pos.sync.reconcile")
async def reconcile_offline_sync(
    tenant_id: str,
    idempotency_key: str,
    payload: dict,
) -> None:
    """Scheduled reconciliation of offline POS transactions.

    TODO(implementation):
    - Identify PENDING transactions older than the policy threshold.
    - Identify duplicate idempotency attempts.
    - Identify negative-stock exceptions requiring manager review.
    - Emit `pos.sync.reconciliation.drift` outbox event.
    """
    raise NotImplementedError


@register("compliance.reconcile")
async def reconcile_compliance(
    tenant_id: str,
    idempotency_key: str,
    payload: dict,
) -> None:
    """Reconcile local compliance state with provider responses."""
    raise NotImplementedError
