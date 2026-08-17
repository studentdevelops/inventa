"""Application services for inventory.

ARCHITECTURE NOTE: These services are the only writers of the
inventory ledger and inventory balances. Every stock-affecting
write funnels through one of them. The `InventoryService` facade
delegates to focused sub-services for transfers, counts, and
transformations.
"""

from decimal import Decimal

from .schemas import (
    AdjustmentCreate,
    CreateStockMovementCommand,
    ReplenishmentPolicyCreate,
    StockCountCreate,
    StockMovementResult,
    TransferCreate,
    TransferDispatchCommand,
    TransferReceiveCommand,
    TransformationExecuteCommand,
)


class InventoryService:
    """Core stock-movement orchestration."""

    async def create_stock_movement(
        self,
        command: CreateStockMovementCommand,
    ) -> StockMovementResult:
        """Create a domain-level stock movement.

        Implementation requirements:
        - Validate the command through the application layer.
        - Resolve the inventory position.
        - Normalize quantity into base UOM.
        - Apply the movement atomically.
        - Append an immutable inventory ledger entry.
        - Update the appropriate inventory balance.
        - Create the corresponding transactional outbox event.
        - Preserve idempotency for offline POS synchronization.

        Actual implementation must be completed by the inventory
        implementation team.
        """
        raise NotImplementedError

    async def get_balance(
        self,
        tenant_id: str,
        location_id: str,
        item_id: str,
    ) -> dict[str, Decimal]:
        """Return the canonical balance record for a (location, item)."""
        raise NotImplementedError

    async def list_ledger(
        self,
        tenant_id: str,
        *,
        item_id: str | None = None,
        location_id: str | None = None,
        cursor: str | None = None,
        limit: int = 100,
    ) -> list[dict[str, object]]:
        """Cursor-paginated ledger view."""
        raise NotImplementedError


class AdjustmentService:
    """Inventory adjustments with reason codes and approval."""

    async def create_adjustment(self, command: AdjustmentCreate) -> str:
        """Create a stock adjustment.

        TODO(implementation):
        - Validate adjustment policy: high-value variances may route
          to an approval queue before posting.
        - Capture before/after on-hand in the ledger entry.
        - Emit `inventory.adjusted` outbox event.
        """
        raise NotImplementedError


class StockCountService:
    """Cycle counts / blind counts."""

    async def create_count(self, command: StockCountCreate) -> str:
        """Create a count document in `DRAFT` state.

        TODO(implementation):
        - If `blind` is True, do not expose current on-hand to the
          counter.
        - Emit `inventory.count.created` outbox event.
        """
        raise NotImplementedError

    async def post_count(self, count_id: str) -> None:
        """Post the count and apply variance.

        TODO(implementation):
        - Compute variance per line.
        - Post a single adjustment with reason code `CYCLE_COUNT`.
        - Emit `inventory.count.posted` outbox event.
        """
        raise NotImplementedError


class TransferService:
    """Inter-location transfers, immutable and in-transit."""

    async def create_transfer(self, command: TransferCreate) -> str:
        """Create a transfer at `DRAFT` state.

        TODO(implementation):
        - Validate distinct source/destination.
        - Reserve source stock immediately or at dispatch per policy.
        - Emit `inventory.transfer.created` outbox event.
        """
        raise NotImplementedError

    async def dispatch_transfer(self, command: TransferDispatchCommand) -> None:
        """Move stock from `AVAILABLE` to `IN_TRANSIT` at source.

        TODO(implementation):
        - Re-check reserved stock.
        - Emit `inventory.transfer.dispatched` outbox event.
        """
        raise NotImplementedError

    async def receive_transfer(self, command: TransferReceiveCommand) -> None:
        """Receive a transfer at destination.

        TODO(implementation):
        - Support partial receipts.
        - Record missing/damaged quantities separately.
        - Emit `inventory.transfer.received` outbox event.
        """
        raise NotImplementedError


class TransformationExecutionService:
    """Executes a transformation recipe atomically.

    ARCHITECTURE NOTE: This is the most demanding transactional
    operation in the system. It must:

    1. Lock source balance rows for all inputs.
    2. Validate stock availability.
    3. Post input consumption ledger rows.
    4. Post output production ledger rows.
    5. Record yield, scrap, and variance.
    6. Emit a `inventory.transformation.executed` outbox event.

    All in one transaction.
    """

    async def execute(self, command: TransformationExecuteCommand) -> str:
        """Execute a transformation.

        TODO(implementation):
        - Resolve the definition (inputs / outputs).
        - Convert all quantities to base UOM.
        - Lock source balances, validate, mutate atomically.
        - Write the TransformationOrder + lines.
        - Emit one outbox event.
        """
        raise NotImplementedError


class ReplenishmentService:
    """Reorder point policies and suggestion generation."""

    async def upsert_policy(self, tenant_id: str, command: ReplenishmentPolicyCreate) -> str:
        """Create or update a replenishment policy.

        TODO(implementation):
        - Emit `inventory.replenishment.policy.upserted` outbox event.
        """
        raise NotImplementedError

    async def generate_suggestions(self, tenant_id: str) -> int:
        """Generate draft reorder suggestions.

        TODO(implementation):
        - Aggregate demand from ledger over a configurable window.
        - Compare against `(available, on_order, in_transit)`.
        - Respect min/max and lead-time targets.
        - Emit `inventory.low_stock` events for low stock items.
        - Return the number of suggestions created.
        """
        raise NotImplementedError

    async def approve_suggestion(self, suggestion_id: str) -> dict[str, object]:
        """Approve a draft suggestion. May trigger a draft PO.

        TODO(implementation):
        - Auto-generated POs must never be posted without explicit
          tenant policy approval.
        """
        raise NotImplementedError


class WarehouseFulfillmentService:
    """Pick / pack / ship workflows."""

    async def create_pick_wave(self, location_id: str, sales_order_ids: list[str]) -> str:
        """Create a pick wave with one task per line.

        TODO(implementation):
        - Run FEFO allocation for expiry-managed items.
        - Honor bin, batch, and serial selection.
        - Emit `inventory.pick.wave.created` outbox event.
        """
        raise NotImplementedError

    async def release_pick_wave(self, wave_id: str) -> None:
        """Release the wave for picking.

        TODO(implementation):
        - Emit `inventory.pick.wave.released` outbox event.
        """
        raise NotImplementedError

    async def confirm_pick_task(self, task_id: str, picked_qty: Decimal) -> None:
        """Confirm a pick task against the actual picked quantity.

        TODO(implementation):
        - Apply variance rules.
        - Emit `inventory.pick.task.confirmed` outbox event.
        """
        raise NotImplementedError

    async def create_shipment(self, task_ids: list[str]) -> str:
        """Create a shipment from confirmed pick tasks.

        TODO(implementation):
        - Capture carrier, tracking, packages.
        - Emit `inventory.shipment.created` outbox event.
        """
        raise NotImplementedError

    async def dispatch_shipment(self, shipment_id: str) -> None:
        """Mark a shipment as dispatched.

        TODO(implementation):
        - Reduce source balance at the dispatch moment.
        - Emit `inventory.shipment.dispatched` outbox event.
        """
        raise NotImplementedError
