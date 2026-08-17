"""Billing / metering jobs."""

from ...shared.queue import register


@register("billing.usage.aggregate")
async def aggregate_usage(
    tenant_id: str,
    idempotency_key: str,
    payload: dict,
) -> None:
    """Aggregate operational usage counters.

    TODO(implementation):
    - For each meter (active SKUs, active users, monthly orders,
      storage bytes, ...), query the authoritative source and
      upsert into `usage_counters`.
    - Emit `billing.usage.aggregated` outbox event.
    """
    raise NotImplementedError


@register("billing.subscription.reconcile")
async def reconcile_subscription(
    tenant_id: str,
    idempotency_key: str,
    payload: dict,
) -> None:
    """Reconcile a tenant's subscription with the provider.

    TODO(implementation):
    - Pull the provider subscription state.
    - Diff with the local subscription.
    - Apply drift corrections (with audit).
    - Emit `billing.reconciliation.found_drift` if drift detected.
    """
    raise NotImplementedError


@register("billing.invoice.render")
async def render_invoice(
    tenant_id: str,
    idempotency_key: str,
    payload: dict,
) -> None:
    """Render a sales invoice to PDF.

    TODO(implementation):
    - Generate the PDF.
    - Upload to object storage.
    - Update the sales invoice with the file reference.
    """
    raise NotImplementedError
