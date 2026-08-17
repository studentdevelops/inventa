"""OCR extraction job.

ARCHITECTURE NOTE: The OCR job runs after the file upload pipeline
has finished its virus scan. The job calls the OCR adapter and
persists the candidate JSON. The candidate JSON is NEVER written
directly to stock; it requires a human review.
"""

from ...shared.queue import register


@register("files.ocr.run")
async def run_ocr(
    tenant_id: str,
    idempotency_key: str,
    payload: dict,
) -> None:
    """Run OCR extraction on an uploaded file.

    TODO(implementation):
    - Resolve the file from object storage.
    - Call the OCR adapter.
    - Persist candidate JSON with confidence values.
    - Emit `purchase.invoice.parsed` outbox event.
    - Move the OcrJob to `SUCCEEDED` or `FAILED`.
    """
    raise NotImplementedError
