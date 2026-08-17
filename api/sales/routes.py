"""FastAPI router for sales."""

from fastapi import APIRouter, status

from .schemas import (
    CustomerCreate,
    CustomerOut,
    PaymentCreate,
    PaymentOut,
    PostInvoiceCommand,
    SalesInvoiceCreate,
    SalesInvoiceOut,
    SalesReturnCreate,
    VoidInvoiceCommand,
)


router = APIRouter(prefix="/v1", tags=["sales"])


@router.post("/customers", response_model=CustomerOut, status_code=status.HTTP_201_CREATED)
async def create_customer(payload: CustomerCreate) -> CustomerOut:
    raise NotImplementedError


@router.post("/sales/invoices", response_model=SalesInvoiceOut, status_code=status.HTTP_201_CREATED)
async def create_invoice(payload: SalesInvoiceCreate) -> SalesInvoiceOut:
    raise NotImplementedError


@router.get("/sales/invoices", response_model=list[SalesInvoiceOut])
async def list_invoices() -> list[SalesInvoiceOut]:
    raise NotImplementedError


@router.get("/sales/invoices/{invoice_id}", response_model=SalesInvoiceOut)
async def get_invoice(invoice_id: str) -> SalesInvoiceOut:
    raise NotImplementedError


@router.post("/sales/invoices/{invoice_id}/post", status_code=status.HTTP_202_ACCEPTED)
async def post_invoice(invoice_id: str, payload: PostInvoiceCommand) -> dict:
    raise NotImplementedError


@router.post("/sales/invoices/{invoice_id}/void", status_code=status.HTTP_202_ACCEPTED)
async def void_invoice(invoice_id: str, payload: VoidInvoiceCommand) -> dict:
    raise NotImplementedError


@router.post("/sales/invoices/{invoice_id}/return", status_code=status.HTTP_201_CREATED)
async def create_return(invoice_id: str, payload: SalesReturnCreate) -> dict:
    raise NotImplementedError


@router.post("/payments", response_model=PaymentOut, status_code=status.HTTP_201_CREATED)
async def record_payment(payload: PaymentCreate) -> PaymentOut:
    raise NotImplementedError
