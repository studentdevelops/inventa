"""Application services for compliance."""

from datetime import datetime
from typing import Any

from .schemas import (
    EInvoiceRetryRequest,
    EInvoiceStatusOut,
    EInvoiceSubmitRequest,
    TaxRegistrationCreate,
    TaxResolveRequest,
    TaxValidationResult,
    TransportComplianceRequest,
    TransportComplianceStatus,
)


class TaxEngineService:
    """Deterministic tax resolution and validation."""

    async def resolve_jurisdiction(
        self,
        tenant_id: str,
        seller_location_id: str,
        buyer_tax_id: str | None,
        transaction_type: str,
        at: datetime,
    ) -> str:
        """Decide which jurisdiction applies.

        TODO(implementation):
        - Decide based on seller registration, buyer registration,
          place of supply, transaction type, and item tax classification.
        """
        raise NotImplementedError

    async def validate_tax(
        self, tenant_id: str, request: TaxResolveRequest
    ) -> TaxValidationResult:
        """Compute deterministic tax for the given lines.

        TODO(implementation):
        - Resolve the active ruleset version.
        - Apply line-level tax classification.
        - Return deterministic, reproducible results.
        - Mark any override lines for audit.
        """
        raise NotImplementedError


class TaxRegistrationService:
    async def register(self, tenant_id: str, command: TaxRegistrationCreate) -> str:
        """Persist a tax registration.

        TODO(implementation):
        - Verify registration number format per jurisdiction.
        - Emit `compliance.tax.registered` outbox event.
        """
        raise NotImplementedError


class EInvoiceService:
    """Submission, status tracking, and retry for e-invoice flows."""

    async def submit(self, tenant_id: str, request: EInvoiceSubmitRequest) -> EInvoiceStatusOut:
        """Submit an invoice to the compliance adapter.

        TODO(implementation):
        - Resolve the jurisdiction and provider.
        - Serialize into the provider's required payload format.
        - Submit through the adapter with exponential backoff.
        - Persist `request_payload` and `response_payload`.
        - Emit `compliance.e_invoice.{submitted,cleared,rejected}` events.
        """
        raise NotImplementedError

    async def get_status(self, submission_id: str) -> EInvoiceStatusOut:
        """Return the current submission status."""
        raise NotImplementedError

    async def retry(self, submission_id: str, request: EInvoiceRetryRequest) -> EInvoiceStatusOut:
        """Retry a failed submission.

        TODO(implementation):
        - Use exponential backoff with bounded retries.
        - Move to dead-letter after the policy-defined retry limit.
        """
        raise NotImplementedError


class TransportComplianceService:
    """E-way bill / transport compliance adapter."""

    async def generate(self, tenant_id: str, request: TransportComplianceRequest) -> TransportComplianceStatus:
        """Generate a transport compliance document.

        TODO(implementation):
        - Block dispatch when transport is legally required and missing.
        - Capture provider response.
        - Emit `compliance.transport.generated` outbox event.
        """
        raise NotImplementedError

    async def get_status(self, document_id: str) -> TransportComplianceStatus:
        raise NotImplementedError
