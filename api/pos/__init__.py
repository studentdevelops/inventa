"""Point-of-Sale bounded context.

ARCHITECTURE NOTE: Owns:
- `pos_registers`
- `pos_sessions`
- `pos_transactions` (the offline-safe envelope)
- `pos_session_totals`
- `offline_sync_receipts` (idempotency-by-key for replay safety)

POS talks to the sales service to post finalized invoices. POS
must support offline operation by accepting locally-validated
transactions and replaying them in client sequence order.
"""

from . import models, repositories, schemas, services, routes

__all__ = ["models", "repositories", "schemas", "services", "routes"]
