"""FastAPI router for integrations."""

from fastapi import APIRouter, status

from .schemas import (
    DeviceBridgeCommand,
    DeviceBridgeResult,
    WebhookDeliveryOut,
    WebhookSubscriptionCreate,
    WebhookSubscriptionOut,
    WebhookSubscriptionUpdate,
    WebhookTestRequest,
    WebhookTestResult,
)


router = APIRouter(prefix="/v1", tags=["integrations"])


@router.get("/events/{event_id}", response_model=dict)
async def get_event(event_id: str) -> dict:
    raise NotImplementedError


@router.get("/webhooks/subscriptions", response_model=list[WebhookSubscriptionOut])
async def list_webhook_subscriptions() -> list[WebhookSubscriptionOut]:
    raise NotImplementedError


@router.post(
    "/webhooks/subscriptions",
    response_model=WebhookSubscriptionOut,
    status_code=status.HTTP_201_CREATED,
)
async def create_webhook_subscription(
    payload: WebhookSubscriptionCreate,
) -> WebhookSubscriptionOut:
    raise NotImplementedError


@router.patch("/webhooks/subscriptions/{subscription_id}", response_model=WebhookSubscriptionOut)
async def update_webhook_subscription(
    subscription_id: str, payload: WebhookSubscriptionUpdate
) -> WebhookSubscriptionOut:
    raise NotImplementedError


@router.delete("/webhooks/subscriptions/{subscription_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_webhook_subscription(subscription_id: str) -> None:
    raise NotImplementedError


@router.post("/webhooks/subscriptions/{subscription_id}/test", response_model=WebhookTestResult)
async def test_webhook(
    subscription_id: str, payload: WebhookTestRequest
) -> WebhookTestResult:
    raise NotImplementedError


@router.get("/webhooks/deliveries", response_model=list[WebhookDeliveryOut])
async def list_webhook_deliveries() -> list[WebhookDeliveryOut]:
    raise NotImplementedError


@router.post(
    "/webhooks/deliveries/{delivery_id}/retry",
    response_model=WebhookDeliveryOut,
    status_code=status.HTTP_202_ACCEPTED,
)
async def retry_webhook_delivery(delivery_id: str) -> WebhookDeliveryOut:
    raise NotImplementedError


@router.post("/device-bridge/commands", response_model=DeviceBridgeResult)
async def submit_device_bridge_command(payload: DeviceBridgeCommand) -> DeviceBridgeResult:
    raise NotImplementedError
