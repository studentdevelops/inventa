"""Inventory bounded context.

ARCHITECTURE NOTE: This is the heart of the system. EVERY stock-affecting
write goes through this module. The inventory ledger is the single
operational truth.

Owns:
- `inventory_lots`
- `inventory_serials`
- `inventory_balances`
- `inventory_ledger` (RANGE-partitioned by `event_at`)
- `stock_transfers`
- `pick_waves`, `pick_tasks`
- `shipments`
- `replenishment_policies`
- `reorder_suggestions`
- `transformation_orders`, `transformation_order_lines`

Hard invariants:
1. Every stock mutation writes one or more ledger entries.
2. Every ledger entry is normalized to base UOM.
3. Every mutation writes an outbox event in the same transaction.
4. Negative stock is denied unless policy explicitly permits it.
5. Concurrent mutations use `SELECT ... FOR UPDATE` or optimistic
   versioning on the balance row.
"""

from . import models, repositories, schemas, services, routes

__all__ = ["models", "repositories", "schemas", "services", "routes"]
