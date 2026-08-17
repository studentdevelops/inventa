"""Webhook / notification jobs."""

from ...shared.queue import register


@register("integrations.webhook.dispatch")
async def dispatch_webhook(
    tenant_id: str,
    idempotency_key: str,
    payload: dict,
) -> None:
    """Dispatch a single webhook event.

    TODO(implementation):
    - Resolve the subscriptions.
    - Sign the payload with the subscription's secret.
    - POST to the endpoint with exponential backoff.
    - Persist the delivery attempt.
    - Move to dead-letter after the policy-defined retry limit.
    """
    raise NotImplementedError


@register("integrations.outbox.drain")
async def drain_outbox(
    tenant_id: str,
    idempotency_key: str,
    payload: dict,
) -> None:
    """Lease a batch of outbox events and dispatch them.

    TODO(implementation):
    - Atomic lease via `UPDATE outbox_events SET published_at = NOW()
      WHERE id = ANY(...) AND published_at IS NULL`.
    - Fan-out to webhook subscriptions and internal listeners.
    - On success, mark `published_at`.
    - On failure, increment `attempts` and back off.
    """
    raise NotImplementedError


@register("notifications.email.send")
async def send_email(
    tenant_id: str,
    idempotency_key: str,
    payload: dict,
) -> None:
    """Send a transactional email.

    TODO(implementation):
    - Choose template.
    - Render.
    - Send via the email adapter.
    - Mark the notification as sent.
    """
    raise NotImplementedError
