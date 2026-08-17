"""Pydantic schemas for inventory."""

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class StockMovementLine(BaseModel):
    """A single line in a stock-affecting document.

    `quantity` is in the commercial UOM chosen by the user. The
    application service normalizes to base UOM before writing the
    ledger.
    """

    item_id: str
    item_uom_id: str
    quantity: Decimal
    unit_cost: Decimal | None = None
    discount: Decimal = Decimal("0")
    tax_rate: Decimal = Decimal("0")
    bin_id: str | None = None
    lot_id: str | None = None
    serial_id: str | None = None
    actual_weight: Decimal | None = None
    measured_uom_id: str | None = None
    source_barcode_payload: str | None = None
    measurement_source: str | None = None
    # Catch-weight / variable-weight: scanned weight may differ from the
    # encoded unit weight.


class CreateStockMovementCommand(BaseModel):
    """Command envelope for creating a stock movement.

    Used by receipt, adjustment, transfer, sale, and transformation
    application services. The mutation type is derived from the
    concrete caller, not stored here.
    """

    location_id: str
    idempotency_key: str | None = None
    occurred_at: datetime | None = None
    reference: str | None = None
    notes: str | None = None
    lines: list[StockMovementLine] = Field(min_length=1)


class StockMovementResult(BaseModel):
    """Result of a successful stock mutation."""

    movement_id: str
    ledger_entry_ids: list[str]
    balance_after: dict[str, Decimal]


class InventoryBalanceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    location_id: str
    bin_id: str | None
    item_id: str
    lot_id: str | None
    serial_id: str | None
    on_hand: Decimal
    reserved: Decimal
    blocked: Decimal
    in_transit: Decimal
    available: Decimal
    projected: Decimal


class InventoryLedgerEntryOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    location_id: str
    item_id: str
    event_type: str
    quantity_delta: Decimal
    unit_cost: Decimal | None
    total_cost: Decimal | None
    source_type: str
    source_id: str
    source_line_id: str | None
    event_at: datetime


class AdjustmentCreate(BaseModel):
    location_id: str
    reason_code: str
    requires_approval: bool = False
    lines: list[StockMovementLine] = Field(min_length=1)


class StockCountCreate(BaseModel):
    """A blind / counted stock-count document."""

    location_id: str
    bin_id: str | None = None
    category_id: str | None = None
    item_id: str | None = None
    blind: bool = True
    lines: list["StockCountLine"] = Field(min_length=1)


class StockCountLine(BaseModel):
    item_id: str
    item_uom_id: str
    counted_qty: Decimal


class TransferCreate(BaseModel):
    source_location_id: str
    destination_location_id: str
    in_transit: bool = False
    lines: list[StockMovementLine] = Field(min_length=1)


class TransferDispatchCommand(BaseModel):
    transfer_id: str


class TransferReceiveCommand(BaseModel):
    transfer_id: str
    lines: list[StockMovementLine] = Field(min_length=1)


class TransformationExecuteCommand(BaseModel):
    definition_id: str
    location_id: str
    lines: list[StockMovementLine] = Field(min_length=1)
    actual_scrap_qty: Decimal = Decimal("0")
    variance_reason: str | None = None


class ReplenishmentPolicyCreate(BaseModel):
    location_id: str
    item_id: str
    supplier_id: str | None = None
    min_qty: Decimal = Decimal("0")
    max_qty: Decimal | None = None
    reorder_point: Decimal | None = None
    safety_stock: Decimal = Decimal("0")
    lead_time_days: Decimal = Decimal("0")
    planning_method: str = "MIN_MAX"


class ReorderSuggestionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    location_id: str
    item_id: str
    suggested_qty: Decimal
    reason: str
    status: str


class AvailabilityQuery(BaseModel):
    location_id: str
    item_ids: list[str]


class AvailabilityResult(BaseModel):
    item_id: str
    on_hand: Decimal
    available: Decimal
    inbound_confirmed: Decimal
    outbound_committed: Decimal


StockCountCreate.model_rebuild()
