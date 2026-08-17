"""FastAPI router for billing."""

from fastapi import APIRouter, status

from .schemas import (
    AddOnOut,
    BillingInvoiceOut,
    BillingWebhookPayload,
    CancelRequest,
    DowngradePreviewRequest,
    DowngradePreviewResponse,
    PaymentMethodCreate,
    PlanOut,
    ReactivateRequest,
    SubscriptionOut,
    UpgradeConfirmRequest,
    UpgradePreviewRequest,
    UpgradePreviewResponse,
    UpgradeResult,
    UsageOut,
)


router = APIRouter(prefix="/v1/billing", tags=["billing"])


@router.get("/subscription", response_model=SubscriptionOut)
async def get_subscription() -> SubscriptionOut:
    raise NotImplementedError


@router.get("/plans", response_model=list[PlanOut])
async def list_plans() -> list[PlanOut]:
    raise NotImplementedError


@router.get("/add-ons", response_model=list[AddOnOut])
async def list_add_ons() -> list[AddOnOut]:
    raise NotImplementedError


@router.get("/usage", response_model=list[UsageOut])
async def get_usage() -> list[UsageOut]:
    raise NotImplementedError


@router.post("/upgrade/preview", response_model=UpgradePreviewResponse)
async def preview_upgrade(payload: UpgradePreviewRequest) -> UpgradePreviewResponse:
    raise NotImplementedError


@router.post("/upgrade", response_model=UpgradeResult)
async def confirm_upgrade(payload: UpgradeConfirmRequest) -> UpgradeResult:
    raise NotImplementedError


@router.post("/downgrade/preview", response_model=DowngradePreviewResponse)
async def preview_downgrade(payload: DowngradePreviewRequest) -> DowngradePreviewResponse:
    raise NotImplementedError


@router.post("/downgrade", response_model=UpgradeResult)
async def confirm_downgrade(payload: DowngradePreviewRequest) -> UpgradeResult:
    raise NotImplementedError


@router.post("/cancel", status_code=status.HTTP_202_ACCEPTED)
async def cancel(payload: CancelRequest) -> dict:
    raise NotImplementedError


@router.post("/reactivate", status_code=status.HTTP_202_ACCEPTED)
async def reactivate(payload: ReactivateRequest) -> dict:
    raise NotImplementedError


@router.get("/invoices", response_model=list[BillingInvoiceOut])
async def list_invoices() -> list[BillingInvoiceOut]:
    raise NotImplementedError


@router.get("/invoices/{invoice_id}", response_model=BillingInvoiceOut)
async def get_invoice(invoice_id: str) -> BillingInvoiceOut:
    raise NotImplementedError


@router.post("/payment-methods", status_code=status.HTTP_201_CREATED)
async def create_payment_method(payload: PaymentMethodCreate) -> dict:
    raise NotImplementedError


@router.post("/webhooks/{provider}", status_code=status.HTTP_202_ACCEPTED)
async def receive_webhook(provider: str, payload: BillingWebhookPayload) -> dict:
    """Provider webhook endpoint.

    TODO(implementation): verify provider signature, then delegate to
    `WebhookIngestionService.ingest`.
    """
    raise NotImplementedError
