"""Pydantic schemas for compliance."""

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class JurisdictionOut(BaseModel):
    code: str
    name: str


class TaxRegistrationCreate(BaseModel):
    location_id: str | None = None
    jurisdiction_code: str
    registration_type: str
    registration_number: str


class TaxRegistrationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    jurisdiction_code: str
    registration_type: str
    registration_number: str
    active: bool


class TaxResolveRequest(BaseModel):
    """Inputs to the tax resolver."""

    seller_location_id: str
    buyer_tax_id: str | None = None
    transaction_type: str
    lines: list["TaxLineInput"]


class TaxLineInput(BaseModel):
    item_id: str
    quantity: float
    unit_price: float
    tax_code: str | None = None


class TaxValidationResult(BaseModel):
    jurisdiction_code: str
    ruleset_version: str
    lines: list[dict[str, Any]]
    total_tax: float


class EInvoiceSubmitRequest(BaseModel):
    invoice_id: str
    idempotency_key: str | None = None


class EInvoiceStatusOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    status: str
    government_reference: str | None
    last_error_code: str | None
    last_error_message: str | None
    retry_count: int
    submitted_at: datetime | None
    cleared_at: datetime | None


class EInvoiceRetryRequest(BaseModel):
    pass


class TransportComplianceRequest(BaseModel):
    source_document_type: str
    source_document_id: str
    carrier_name: str
    vehicle_number: str


class TransportComplianceStatus(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    status: str
    document_number: str | None
    response: dict[str, Any] | None


TaxResolveRequest.model_rebuild()
