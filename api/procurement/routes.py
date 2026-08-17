"""FastAPI router for procurement."""

from fastapi import APIRouter, status

from .schemas import (
    PurchaseInvoiceReviewCommand,
    PurchaseInvoiceUploadResponse,
    PurchaseOrderCreate,
    PurchaseOrderOut,
    SupplierCreate,
    SupplierOut,
)


router = APIRouter(prefix="/v1", tags=["procurement"])


@router.post("/suppliers", response_model=SupplierOut, status_code=status.HTTP_201_CREATED)
async def create_supplier(payload: SupplierCreate) -> SupplierOut:
    raise NotImplementedError


@router.post("/purchase-orders", response_model=PurchaseOrderOut, status_code=status.HTTP_201_CREATED)
async def create_purchase_order(payload: PurchaseOrderCreate) -> PurchaseOrderOut:
    raise NotImplementedError


@router.get("/purchase-orders", response_model=list[PurchaseOrderOut])
async def list_purchase_orders() -> list[PurchaseOrderOut]:
    raise NotImplementedError


@router.get("/purchase-orders/{po_id}", response_model=PurchaseOrderOut)
async def get_purchase_order(po_id: str) -> PurchaseOrderOut:
    raise NotImplementedError


@router.post("/purchase-orders/{po_id}/approve", status_code=status.HTTP_202_ACCEPTED)
async def approve_purchase_order(po_id: str) -> dict:
    raise NotImplementedError


@router.post("/purchase-orders/{po_id}/receive", status_code=status.HTTP_202_ACCEPTED)
async def receive_purchase_order(po_id: str, payload: dict) -> dict:
    raise NotImplementedError


@router.post(
    "/purchase-invoices/upload",
    response_model=PurchaseInvoiceUploadResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
async def upload_purchase_invoice(
    idempotency_key: str, payload: dict
) -> PurchaseInvoiceUploadResponse:
    raise NotImplementedError


@router.post("/purchase-invoices/{invoice_id}/review", status_code=status.HTTP_202_ACCEPTED)
async def review_purchase_invoice(
    invoice_id: str, payload: PurchaseInvoiceReviewCommand
) -> dict:
    raise NotImplementedError


@router.post("/purchase-invoices/{invoice_id}/post", status_code=status.HTTP_202_ACCEPTED)
async def post_purchase_invoice(invoice_id: str) -> dict:
    raise NotImplementedError
