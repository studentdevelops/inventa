"""Reporting / export jobs."""

from ...shared.queue import register


@register("reporting.export.generate")
async def generate_export(
    tenant_id: str,
    idempotency_key: str,
    payload: dict,
) -> None:
    """Generate an export file.

    TODO(implementation):
    - Stream the export rows into a CSV/XLSX file.
    - Upload to object storage.
    - Update the export job with a download URL.
    - Emit `reporting.export.completed` outbox event.
    """
    raise NotImplementedError


@register("reporting.dashboard.aggregate")
async def aggregate_dashboard(
    tenant_id: str,
    idempotency_key: str,
    payload: dict,
) -> None:
    """Pre-aggregate dashboard KPIs.

    TODO(implementation):
    - Compute domain-specific KPIs.
    - Persist to a read model table.
    - Emit metrics.
    """
    raise NotImplementedError
