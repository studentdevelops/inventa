"""Pydantic schemas for sales."""

from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class CustomerCreate(BaseModel):
    name: str
    credit_limit: Decimal = Decimal("0")
    payment_terms_days: int = 0


class CustomerOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    name: str
    credit_limit: Decimal
    payment_terms_days: int


class SalesInvoiceLineCreate(BaseModel):
    item_id: str
    item_uom_id: str
    quantity: Decimal
    unit_price: Decimal
    discount: Decimal = Decimal("0")
    tax_rate: Decimal = Decimal("0")
    actual_weight: Decimal | None = None
    measured_uom_id: str | None = None
    source_barcode_payload: str | None = None
    measurement_source: str | None = None


class SalesInvoiceCreate(BaseModel):
    customer_id: str | None = None
    location_id: str
    invoice_number: str | None = None  # server may assign
    lines: list[SalesInvoiceLineCreate] = Field(min_length=1)
    payment_method: str | None = None
    idempotency_key: str | None = None


class SalesInvoiceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    invoice_number: str
    customer_id: str | None
    location_id: str
    status: str
    payment_status: str
    total: Decimal
    created_at: datetime


class SalesReturnCreate(BaseModel):
    sales_invoice_id: str
    reason: str
    condition_code: str  # sellable | damaged | quarantine | scrap
    lines: list["SalesReturnLineCreate"]


class SalesReturnLineCreate(BaseModel):
    sales_invoice_line_id: str
    quantity: Decimal
    item_uom_id: str


class PostInvoiceCommand(BaseModel):
    invoice_id: str
    idempotency_key: str | None = None


class VoidInvoiceCommand(BaseModel):
    invoice_id: str
    reason: str


class PaymentCreate(BaseModel):
    document_type: str
    document_id: str
    method: str
    amount: Decimal
    provider_ref: str | None = None
    external_event_id: str | None = None
    idempotency_key: str | None = None


class PaymentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    document_type: str
    document_id: str
    method: str
    amount: Decimal
    status: str


SalesReturnCreate.model_rebuild()
