"""Webhooks and notification services."""

from .schemas import (
    DeviceBridgeCommand,
    DeviceBridgeResult,
    NotificationOut,
    WebhookDeliveryOut,
    WebhookSubscriptionCreate,
    WebhookSubscriptionOut,
    WebhookSubscriptionUpdate,
    WebhookTestRequest,
    WebhookTestResult,
)


class WebhookSubscriptionService:
    async def create(self, tenant_id: str, command: WebhookSubscriptionCreate) -> WebhookSubscriptionOut:
        """Create a webhook subscription.

        TODO(implementation):
        - Validate event types against the published catalog.
        - Store the secret reference (do not store raw secrets).
        - Emit `integrations.webhook.created` outbox event.
        """
        raise NotImplementedError

    async def update(self, subscription_id: str, command: WebhookSubscriptionUpdate) -> WebhookSubscriptionOut:
        raise NotImplementedError

    async def delete(self, subscription_id: str) -> None:
        raise NotImplementedError

    async def list_subscriptions(self, tenant_id: str) -> list[WebhookSubscriptionOut]:
        raise NotImplementedError

    async def test(self, subscription_id: str, request: WebhookTestRequest) -> WebhookTestResult:
        """Send a test event to the endpoint.

        TODO(implementation):
        - Render a sample payload.
        - Sign with the subscription's secret.
        - Record the test delivery.
        """
        raise NotImplementedError

    async def list_deliveries(self, subscription_id: str) -> list[WebhookDeliveryOut]:
        raise NotImplementedError

    async def retry_delivery(self, delivery_id: str) -> WebhookDeliveryOut:
        """Retry a failed delivery.

        TODO(implementation):
        - Use exponential backoff with bounded retries.
        - Move to dead-letter after the policy-defined retry limit.
        """
        raise NotImplementedError


class NotificationService:
    async def send(self, tenant_id: str, channel: str, target: str, payload: dict) -> NotificationOut:
        """Send a user-facing notification.

        Channels: email | sms | webhook | in_app.
        """
        raise NotImplementedError


class OutboxDispatcherService:
    """Drains the outbox table and publishes events to subscribers."""

    async def dispatch_pending(self, batch_size: int = 100) -> int:
        """Dispatch a batch of pending outbox events.

        TODO(implementation):
        - Atomic lease (UPDATE ... WHERE published_at IS NULL).
        - For each event, fan-out to webhook subscriptions and
          internal listeners.
        - On success, mark `published_at`.
        - On failure, increment `attempts` and back off.
        - Implement dead-letter handling.
        """
        raise NotImplementedError


class DeviceBridgeService:
    """Coordinates the local device bridge protocol."""

    async def submit(self, tenant_id: str, command: DeviceBridgeCommand) -> DeviceBridgeResult:
        """Submit a command to the device bridge.

        TODO(implementation):
        - The bridge is a separate process per device. It polls the
          server for queued commands and returns results.
        - Idempotent on `command_id`.
        """
        raise NotImplementedError
