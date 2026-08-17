"""Integrations bounded context.

ARCHITECTURE NOTE: This module owns ALL adapters to external systems.

The application's domain layers NEVER call external APIs directly.
Adapters implement provider-neutral interfaces; the choice of
provider is wired at startup.

Owns:
- Payment provider adapters (Razorpay, Stripe, custom)
- Compliance provider adapters (GSTN, SdI, ZATCA, ...)
- OCR engines
- Storage adapters
- Webhook delivery
- Device bridge protocol
"""

from . import schemas, adapters, services, routes

__all__ = ["schemas", "adapters", "services", "routes"]
