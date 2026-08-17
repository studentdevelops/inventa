"""Application services for procurement."""

from .schemas import (
    PurchaseInvoiceReviewCommand,
    PurchaseInvoiceUploadResponse,
    PurchaseOrderCreate,
    SupplierCreate,
)


class SupplierService:
    async def create_supplier(self, tenant_id: str, command: SupplierCreate) -> str:
        """Create a supplier.

        TODO(implementation):
        - Validate external_ref uniqueness.
        - Emit `procurement.supplier.created` outbox event.
        """
        raise NotImplementedError


class PurchaseOrderService:
    async def create_purchase_order(self, tenant_id: str, command: PurchaseOrderCreate) -> str:
        """Create a PO in `DRAFT` state.

        TODO(implementation):
        - Convert each line to base UOM.
        - Emit `procurement.po.created` outbox event.
        """
        raise NotImplementedError

    async def approve_purchase_order(self, po_id: str) -> None:
        """Approve a PO.

        TODO(implementation):
        - Enforce tenant approval policy.
        - Emit `procurement.po.approved` outbox event.
        """
        raise NotImplementedError

    async def receive_purchase_order(
        self, po_id: str, lines: list[dict]
    ) -> dict[str, object]:
        """Receive against a PO.

        TODO(implementation):
        - Create the inventory receipt through the inventory service.
        - Mark PO status `received` / `partially_received`.
        - Emit `procurement.po.received` outbox event.
        """
        raise NotImplementedError


class InvoiceCaptureService:
    """Supplier invoice upload + OCR review pipeline."""

    async def upload(
        self,
        tenant_id: str,
        file_id: str,
        idempotency_key: str,
    ) -> PurchaseInvoiceUploadResponse:
        """Upload a supplier invoice.

        TODO(implementation):
        - Virus scan the file via the files module.
        - Persist the purchase invoice in `PROCESSING` state.
        - Enqueue an OCR job.
        - Acknowledge within 1s per performance target.
        """
        raise NotImplementedError

    async def review(
        self, invoice_id: str, command: PurchaseInvoiceReviewCommand
    ) -> None:
        """Apply human corrections to OCR output.

        TODO(implementation):
        - Persist user corrections as first-class edits.
        - Allow `CONFIRMED` lines to feed the post step.
        - Emit `purchase.invoice.reviewed` outbox event.
        """
        raise NotImplementedError

    async def post(self, invoice_id: str) -> None:
        """Convert the reviewed invoice into a receipt + payable.

        TODO(implementation):
        - Compute price and quantity variance against the PO.
        - Require approval when variance exceeds policy.
        - Create the inventory receipt through the inventory service.
        - Emit `purchase.invoice.posted` outbox event.
        """
        raise NotImplementedError
