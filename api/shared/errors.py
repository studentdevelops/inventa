"""Canonical error contract.

ARCHITECTURE NOTE: The API surface MUST return errors in the canonical
shape declared in BRD/FSD §13.4:

```json
{
  "error": {
    "code": "INSUFFICIENT_STOCK",
    "message": "...",
    "details": { ... },
    "request_id": "req_..."
  }
}
```

Domain code raises `DomainError`; the error-handler middleware translates
it into the JSON shape.

Subclasses declare `code` and `http_status` as class attributes and are
instantiated with `message` + optional `details`.
"""

from typing import Any


class DomainError(Exception):
    """Base class for all expected business errors.

    Class attributes `code` and `http_status` are the defaults for all
    instances; subclasses override them per error type.
    """

    code = "DOMAIN_ERROR"
    http_status = 400

    def __init__(
        self,
        message: str,
        *,
        code: str | None = None,
        http_status: int | None = None,
        details: dict[str, Any] | None = None,
    ) -> None:
        self.code = code or self.__class__.code
        self.message = message
        self.http_status = http_status or self.__class__.http_status
        self.details = details or {}
        super().__init__(self.message)


class InsufficientStockError(DomainError):
    code = "INSUFFICIENT_STOCK"
    http_status = 409


class NegativeStockDeniedError(DomainError):
    code = "NEGATIVE_STOCK_DENIED"
    http_status = 409


class TenantMismatchError(DomainError):
    code = "TENANT_MISMATCH"
    http_status = 403


class LocationForbiddenError(DomainError):
    code = "LOCATION_FORBIDDEN"
    http_status = 403


class EntitlementExceededError(DomainError):
    code = "ENTITLEMENT_EXCEEDED"
    http_status = 402


class ComplianceBlockedError(DomainError):
    code = "COMPLIANCE_BLOCKED"
    http_status = 409


class CompliancePendingError(DomainError):
    code = "COMPLIANCE_PENDING"
    http_status = 202


class IdempotencyKeyAlreadyUsedError(DomainError):
    code = "IDEMPOTENCY_KEY_REUSED"
    http_status = 409