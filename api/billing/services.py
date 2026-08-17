"""Application services for billing."""

from datetime import datetime
from decimal import Decimal

from .schemas import (
    BillingWebhookPayload,
    CancelRequest,
    DowngradePreviewRequest,
    DowngradePreviewResponse,
    ReactivateRequest,
    UpgradeConfirmRequest,
    UpgradePreviewRequest,
    UpgradePreviewResponse,
    UpgradeResult,
)


class BillingService:
    """Subscription / plan / entitlement orchestration."""

    async def get_subscription(self, tenant_id: str) -> dict[str, object]:
        """Return the current subscription with plan and add-on codes."""
        raise NotImplementedError

    async def list_plans(self) -> list[dict[str, object]]:
        raise NotImplementedError

    async def list_add_ons(self) -> list[dict[str, object]]:
        raise NotImplementedError


class UpgradeService:
    """Plan upgrades and downgrades with proration."""

    async def preview_upgrade(
        self, tenant_id: str, request: UpgradePreviewRequest
    ) -> UpgradePreviewResponse:
        """Compute entitlements, proration, taxes, and credits.

        TODO(implementation):
        - Resolve current and target plan entitlements.
        - Apply add-on deltas.
        - Compute proration using the provider's billing period
          timestamps (not a fixed 30-day divisor).
        - Apply tax rules per jurisdiction.
        - Return a deterministic preview for the same inputs.
        """
        raise NotImplementedError

    async def confirm_upgrade(
        self, tenant_id: str, request: UpgradeConfirmRequest
    ) -> UpgradeResult:
        """Apply the upgrade transactionally.

        TODO(implementation):
        - Verify payment authorization.
        - Update subscription + subscription_lines.
        - Recompute and persist the entitlement snapshot.
        - Provision new resources (location/seat/register).
        - Emit `billing.subscription.upgraded` and
          `entitlement.changed` outbox events.
        - Make failed upgrades leave the existing plan intact.
        """
        raise NotImplementedError

    async def preview_downgrade(
        self, tenant_id: str, request: DowngradePreviewRequest
    ) -> DowngradePreviewResponse:
        """Compute credits for a downgrade.

        TODO(implementation):
        - Compute prorated credits using the actual period.
        - Refuse the downgrade if it would violate current usage.
        """
        raise NotImplementedError

    async def confirm_downgrade(
        self, tenant_id: str, request: DowngradePreviewRequest
    ) -> UpgradeResult:
        """Apply a downgrade.

        TODO(implementation):
        - Apply at the end of the current period.
        - Recompute the entitlement snapshot.
        - Emit `billing.subscription.downgraded` outbox event.
        """
        raise NotImplementedError

    async def cancel(self, tenant_id: str, request: CancelRequest) -> None:
        """Cancel a subscription.

        TODO(implementation):
        - Move state to `CANCEL_PENDING` until the period ends.
        - Emit `billing.subscription.cancel_pending` outbox event.
        """
        raise NotImplementedError

    async def reactivate(self, tenant_id: str, request: ReactivateRequest) -> None:
        """Reverse a pending cancellation."""
        raise NotImplementedError


class WebhookIngestionService:
    """Idempotent ingestion of provider webhooks."""

    async def ingest(self, tenant_id: str, payload: BillingWebhookPayload) -> None:
        """Apply a provider webhook.

        TODO(implementation):
        - Verify the provider signature.
        - Idempotency check on `external_event_id`.
        - Normalize to internal state machine.
        - Reconcile with local subscription.
        - Emit `billing.payment.{succeeded,failed}` outbox events.
        - Emit `entitlement.changed` when state changes.
        """
        raise NotImplementedError


class UsageMeteringService:
    """Asynchronous aggregation of usage counters."""

    async def increment(
        self,
        tenant_id: str,
        meter_key: str,
        delta: Decimal,
        period_start: datetime,
    ) -> None:
        """Increment a usage counter.

        TODO(implementation):
        - Use the operational DB to count, not the front-end counter.
        - Idempotent on the (tenant_id, meter_key, period_start) key.
        - Emit metrics for observability.
        """
        raise NotImplementedError

    async def list_usage(self, tenant_id: str) -> list[dict[str, object]]:
        """Return current usage for the tenant."""
        raise NotImplementedError


class PaymentMethodService:
    """Manages tenant payment methods through the payment provider."""

    async def create_payment_method(self, tenant_id: str, provider_token: str) -> str:
        """Persist a payment method.

        TODO(implementation):
        - Forward the token to the provider.
        - Never store raw card data locally.
        """
        raise NotImplementedError


class ReconcilerService:
    """Scheduled reconciliation between the provider and the local billing model."""

    async def reconcile(self, tenant_id: str) -> dict[str, object]:
        """Reconcile a tenant's billing state with the provider.

        TODO(implementation):
        - Detect drift in subscription status.
        - Detect missing or duplicate webhooks.
        - Emit `billing.reconciliation.found_drift` outbox event when
          drift is detected.
        """
        raise NotImplementedError
