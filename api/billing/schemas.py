"""Pydantic schemas for billing."""

from datetime import datetime
from decimal import Decimal
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class PlanOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    code: str
    name: str
    tier: int
    billing_interval: str


class AddOnOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    code: str
    name: str
    pricing_model: str


class SubscriptionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    tenant_id: str
    status: str
    current_period_start: datetime
    current_period_end: datetime
    plan_codes: list[str] = Field(default_factory=list)
    add_on_codes: list[str] = Field(default_factory=list)


class AddOnChange(BaseModel):
    type: str  # location | seat | register | add_on
    code: str | None = None
    quantity_delta: int = 1


class UpgradePreviewRequest(BaseModel):
    target_plan_code: str
    changes: list[AddOnChange] = Field(default_factory=list)
    effective_mode: str = "immediate"  # immediate | period_end


class UpgradePreviewResponse(BaseModel):
    current_entitlements: dict[str, Any]
    proposed_entitlements: dict[str, Any]
    delta: dict[str, Any]
    proration_charge: Decimal
    tax: Decimal
    credits: Decimal
    net_due: Decimal
    payment_intent_ref: str
    effective_at: datetime
    provisioning_actions: list[dict[str, Any]]


class UpgradeConfirmRequest(BaseModel):
    target_plan_code: str
    changes: list[AddOnChange] = Field(default_factory=list)
    payment_intent_ref: str
    idempotency_key: str | None = None


class UpgradeResult(BaseModel):
    subscription_id: str
    new_entitlements: dict[str, Any]
    effective_at: datetime


class DowngradePreviewRequest(BaseModel):
    target_plan_code: str
    changes: list[AddOnChange] = Field(default_factory=list)


class DowngradePreviewResponse(BaseModel):
    credits: Decimal
    proposed_entitlements: dict[str, Any]
    effective_at: datetime


class CancelRequest(BaseModel):
    reason: str | None = None
    cancel_at: str = "period_end"  # immediate | period_end


class ReactivateRequest(BaseModel):
    pass


class PaymentMethodCreate(BaseModel):
    provider_token: str
    brand: str | None = None
    last4: str | None = None


class BillingInvoiceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    number: str
    issued_at: datetime
    currency: str
    total: Decimal


class BillingWebhookPayload(BaseModel):
    """Provider webhook envelope.

    TODO(implementation): confirm the provider-specific envelope
    (Razorpay, Stripe, ...) and validate the signature.
    """

    external_event_id: str
    event_type: str
    payload: dict[str, Any]


class UsageOut(BaseModel):
    meter_key: str
    period_start: datetime
    period_end: datetime
    quantity: Decimal
    limit: Decimal | None = None
    over: bool = False
