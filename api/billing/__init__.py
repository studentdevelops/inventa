"""Billing bounded context.

ARCHITECTURE NOTE: Owns:
- `plans` and `plan_entitlements`
- `add_ons`
- `subscriptions`
- `subscription_lines`
- `entitlement_snapshots`
- `entitlement_change_events`
- `billing_events`
- `usage_counters`
- `billing_invoices` (local; provider invoices are mirrored)

The payment provider is an EXTERNAL system. The application
owns a local subscription and entitlement model. The provider
informs us via webhooks; the application translates the event
into an internal subscription state change.
"""

from . import models, repositories, schemas, services, routes

__all__ = ["models", "repositories", "schemas", "services", "routes"]
