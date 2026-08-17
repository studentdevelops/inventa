"""Pydantic schemas for integrations."""

from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, EmailStr


class WebhookSubscriptionCreate(BaseModel):
    endpoint_url: str
    secret_ref: str
    events: list[str]


class WebhookSubscriptionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    endpoint_url: str
    events: list[str]
    active: bool
    created_at: datetime


class WebhookSubscriptionUpdate(BaseModel):
    endpoint_url: str | None = None
    events: list[str] | None = None
    active: bool | None = None


class WebhookDeliveryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    webhook_subscription_id: str
    event_id: str
    attempt_no: int
    status: str
    response_code: int | None
    next_retry_at: datetime | None
    delivered_at: datetime | None


class WebhookTestRequest(BaseModel):
    event_type: str
    sample_payload: dict[str, Any]


class WebhookTestResult(BaseModel):
    delivery_id: str
    status: str
    response_code: int | None


class NotificationChannelCreate(BaseModel):
    channel: str  # email | sms | webhook | in_app
    target: str  # email | phone | webhook_url | user_id


class NotificationOut(BaseModel):
    id: str
    channel: str
    target: str
    status: str
    sent_at: datetime | None


class DeviceBridgeCommand(BaseModel):
    """A command intended for the local POS device bridge."""

    command_id: str
    device_id: str
    operation: str  # print_receipt | print_label | read_scale | read_serial
    payload: dict[str, Any]


class DeviceBridgeResult(BaseModel):
    command_id: str
    status: str
    result: dict[str, Any] | None = None
    error: str | None = None
