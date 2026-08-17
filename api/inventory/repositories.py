"""Repository interfaces for inventory.

ARCHITECTURE NOTE: All inventory mutations here are no-ops in the
skeleton. Implementations must:

- Acquire `SELECT ... FOR UPDATE` on the balance row.
- Validate available quantity against `(on_hand - reserved - blocked)`.
- Insert immutable ledger entries.
- Update the balance row in the same transaction.
- Append an outbox event in the same transaction.

`adjust_negative_stock` is gated by `tenant_policy.allow_negative_stock`.
"""

from collections.abc import Iterable
from typing import Protocol

from . import models


class InventoryBalanceRepository(Protocol):
    def get_bucket(
        self,
        tenant_id: str,
        location_id: str,
        item_id: str,
        *,
        bin_id: str | None = None,
        lot_id: str | None = None,
        serial_id: str | None = None,
    ) -> models.InventoryBalance | None: ...
    def lock_bucket(self, tenant_id: str, location_id: str, item_id: str, **dims: str | None) -> models.InventoryBalance: ...
    def upsert(self, balance: models.InventoryBalance) -> None: ...
    def list_for_item(self, item_id: str) -> Iterable[models.InventoryBalance]: ...


class InventoryLedgerRepository(Protocol):
    def append(self, entry: models.InventoryLedger) -> None: ...
    def list(
        self,
        tenant_id: str,
        *,
        item_id: str | None = None,
        location_id: str | None = None,
        since: str | None = None,
        cursor: str | None = None,
        limit: int = 100,
    ) -> Iterable[models.InventoryLedger]: ...


class StockTransferRepository(Protocol):
    def get(self, transfer_id: str) -> models.StockTransfer | None: ...
    def add(self, transfer: models.StockTransfer) -> None: ...
    def update_status(self, transfer_id: str, status: str, **fields: object) -> None: ...


class TransformationOrderRepository(Protocol):
    def add(self, order: models.TransformationOrder) -> None: ...
    def get(self, order_id: str) -> models.TransformationOrder | None: ...
    def update(self, order_id: str, **fields: object) -> None: ...


class ReplenishmentPolicyRepository(Protocol):
    def get(self, policy_id: str) -> models.ReplenishmentPolicy | None: ...
    def upsert(self, policy: models.ReplenishmentPolicy) -> None: ...
    def list_active(self, tenant_id: str, location_id: str) -> Iterable[models.ReplenishmentPolicy]: ...


class ReorderSuggestionRepository(Protocol):
    def add(self, suggestion: models.ReorderSuggestion) -> None: ...
    def list_open(self, tenant_id: str) -> Iterable[models.ReorderSuggestion]: ...
    def update_status(self, suggestion_id: str, status: str) -> None: ...
