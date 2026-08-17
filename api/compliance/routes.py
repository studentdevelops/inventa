"""FastAPI router for compliance."""

from fastapi import APIRouter, status

from .schemas import (
    EInvoiceRetryRequest,
    EInvoiceStatusOut,
    EInvoiceSubmitRequest,
    JurisdictionOut,
    TaxRegistrationCreate,
    TaxRegistrationOut,
    TaxResolveRequest,
    TaxValidationResult,
    TransportComplianceRequest,
    TransportComplianceStatus,
)


router = APIRouter(prefix="/v1", tags=["compliance"])


@router.get("/tax/jurisdictions", response_model=list[JurisdictionOut])
async def list_jurisdictions() -> list[JurisdictionOut]:
    raise NotImplementedError


@router.get("/tax/registrations", response_model=list[TaxRegistrationOut])
async def list_tax_registrations() -> list[TaxRegistrationOut]:
    raise NotImplementedError


@router.post(
    "/tax/registrations",
    response_model=TaxRegistrationOut,
    status_code=status.HTTP_201_CREATED,
)
async def register_tax(payload: TaxRegistrationCreate) -> TaxRegistrationOut:
    raise NotImplementedError


@router.post("/invoices/{invoice_id}/validate-tax", response_model=TaxValidationResult)
async def validate_tax(invoice_id: str, payload: TaxResolveRequest) -> TaxValidationResult:
    raise NotImplementedError


@router.post("/invoices/{invoice_id}/e-invoice/submit", response_model=EInvoiceStatusOut)
async def submit_e_invoice(invoice_id: str, payload: EInvoiceSubmitRequest) -> EInvoiceStatusOut:
    raise NotImplementedError


@router.get("/invoices/{invoice_id}/e-invoice/status", response_model=EInvoiceStatusOut)
async def get_e_invoice_status(invoice_id: str) -> EInvoiceStatusOut:
    raise NotImplementedError


@router.post("/invoices/{invoice_id}/e-invoice/retry", response_model=EInvoiceStatusOut)
async def retry_e_invoice(invoice_id: str, payload: EInvoiceRetryRequest) -> EInvoiceStatusOut:
    raise NotImplementedError


@router.post(
    "/documents/{document_id}/transport-compliance",
    response_model=TransportComplianceStatus,
    status_code=status.HTTP_201_CREATED,
)
async def generate_transport_compliance(
    document_id: str, payload: TransportComplianceRequest
) -> TransportComplianceStatus:
    raise NotImplementedError


@router.get(
    "/documents/{document_id}/transport-compliance/status",
    response_model=TransportComplianceStatus,
)
async def get_transport_compliance_status(
    document_id: str,
) -> TransportComplianceStatus:
    raise NotImplementedError
