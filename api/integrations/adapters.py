"""Provider-neutral adapter interfaces.

ARCHITECTURE NOTE: The application's domain layer never imports
a provider SDK. It only depends on the interfaces defined here.
Concrete implementations live in sibling files (e.g.
`adapters/razorpay.py`, `adapters/gstn.py`).
"""

from datetime import datetime
from decimal import Decimal
from typing import Any, Protocol


class PaymentProviderAdapter(Protocol):
    """Provider-neutral payment interface."""

    async def create_customer(self, tenant_id: str, email: str, name: str) -> str: ...
    async def create_payment_intent(
        self,
        amount: Decimal,
        currency: str,
        *,
        customer_ref: str,
        metadata: dict[str, Any],
    ) -> dict[str, Any]: ...
    async def confirm_payment(self, payment_intent_ref: str) -> dict[str, Any]: ...
    async def refund(self, payment_ref: str, amount: Decimal) -> dict[str, Any]: ...
    async def verify_webhook_signature(
        self, body: bytes, signature: str
    ) -> dict[str, Any]: ...


class ComplianceAdapter(Protocol):
    """Provider-neutral compliance interface.

    Implementations MUST operate on jurisdiction-neutral inputs and
    return jurisdiction-specific outputs. The adapter is the ONLY
    place that knows about a country-specific portal.
    """

    async def submit_e_invoice(
        self,
        jurisdiction_code: str,
        payload: dict[str, Any],
        *,
        submission_key: str,
    ) -> dict[str, Any]: ...
    async def poll_status(
        self, jurisdiction_code: str, government_reference: str
    ) -> dict[str, Any]: ...
    async def cancel(
        self, jurisdiction_code: str, government_reference: str, reason: str
    ) -> dict[str, Any]: ...


class OcrEngineAdapter(Protocol):
    """Provider-neutral OCR interface."""

    async def extract(
        self, file_url: str, engine_version: str
    ) -> dict[str, Any]: ...


class StorageAdapter(Protocol):
    """Provider-neutral object storage."""

    async def put(self, key: str, data: bytes, content_type: str | None) -> None: ...
    async def get(self, key: str) -> bytes: ...
    async def presigned_put(self, key: str, expires_in: int) -> str: ...
    async def presigned_get(self, key: str, expires_in: int) -> str: ...
    async def delete(self, key: str) -> None: ...


class VirusScanAdapter(Protocol):
    """Provider-neutral virus scan interface."""

    async def scan(self, key: str) -> dict[str, Any]: ...


class EmailAdapter(Protocol):
    """Provider-neutral email interface."""

    async def send(self, *, to: str, subject: str, body: str, html: str | None = None) -> str: ...
