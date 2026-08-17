"""Data-retention jobs."""

from ...shared.queue import register


@register("retention.ledger.archive")
async def archive_ledger(
    tenant_id: str,
    idempotency_key: str,
    payload: dict,
) -> None:
    """Archive old ledger partitions.

    TODO(implementation):
    - Detach partitions older than the retention window.
    - Move to cold storage.
    - Update the retention watermark.
    """
    raise NotImplementedError


@register("retention.audit.archive")
async def archive_audit_events(
    tenant_id: str,
    idempotency_key: str,
    payload: dict,
) -> None:
    """Retain audit events for the legally required window."""
    raise NotImplementedError
