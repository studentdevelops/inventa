"""Pydantic schemas for procurement."""

from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class SupplierCreate(BaseModel):
    name: str
    external_ref: str | None = None


class SupplierOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    external_ref: str | None


class PurchaseOrderCreate(BaseModel):
    supplier_id: str
    destination_location_id: str
    order_date: date
    expected_date: date | None = None
    lines: list["PurchaseOrderLineCreate"] = Field(min_length=1)


class PurchaseOrderLineCreate(BaseModel):
    item_id: str
    item_uom_id: str
    ordered_qty: Decimal
    unit_cost: Decimal
    tax_rate: Decimal = Decimal("0")


class PurchaseOrderOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    supplier_id: str
    destination_location_id: str
    status: str
    order_date: date
    expected_date: date | None


class PurchaseInvoiceUploadResponse(BaseModel):
    document_id: str
    status: str
    source_file_id: str


class PurchaseInvoiceReviewCommand(BaseModel):
    """Human-corrected OCR review payload."""

    invoice_number: str | None = None
    invoice_date: date | None = None
    payment_type: str | None = None
    lines: list["PurchaseInvoiceLineReview"]


class PurchaseInvoiceLineReview(BaseModel):
    id: str
    item_id: str | None = None
    item_uom_id: str | None = None
    quantity: Decimal | None = None
    unit_cost: Decimal | None = None
    discount: Decimal | None = None
    tax: Decimal | None = None
    review_status: str  # CONFIRMED | REJECTED


PurchaseOrderCreate.model_rebuild()
PurchaseInvoiceReviewCommand.model_rebuild()
