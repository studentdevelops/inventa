"""SQLAlchemy ORM models for inventory.

ARCHITECTURE NOTE: `inventory_ledger` MUST be range-partitioned by
`event_at` (monthly partitions as a baseline). SQLAlchemy declarative
syntax does not natively express partitioning; the partitioning DDL
is created in a migration via `op.execute("CREATE TABLE ... PARTITION BY RANGE ...")`.

This module declares the logical table only. The migration is the
source of truth for partition management.
"""

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    Date,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import UUID

from ..shared.db import Base


class InventoryLot(Base):
    __tablename__ = "inventory_lots"
    __table_args__ = (
        UniqueConstraint("tenant_id", "item_id", "lot_no", name="uq_inventory_lots"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    item_id = Column(UUID(as_uuid=True), ForeignKey("items.id"), nullable=False)
    lot_no = Column(String, nullable=False)
    manufacture_date = Column(Date, nullable=True)
    expiry_date = Column(Date, nullable=True)


class InventorySerial(Base):
    __tablename__ = "inventory_serials"
    __table_args__ = (
        UniqueConstraint("tenant_id", "item_id", "serial_no", name="uq_inventory_serials"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    item_id = Column(UUID(as_uuid=True), ForeignKey("items.id"), nullable=False)
    serial_no = Column(String, nullable=False)
    status = Column(String, nullable=False)


class InventoryBalance(Base):
    """Aggregated current state at a (bin, item, lot, serial) bucket."""

    __tablename__ = "inventory_balances"
    __table_args__ = (
        Index(
            "uq_inventory_balance_bucket",
            "tenant_id", "location_id", "bin_id", "item_id", "lot_id", "serial_id",
            unique=True,
        ),
        Index(
            "ix_inventory_balances_location_item",
            "tenant_id", "location_id", "item_id",
        ),
        Index(
            "ix_inventory_balances_location_bin",
            "tenant_id", "location_id", "bin_id",
        ),
    )

    id = Column(UUID(as_uuid=True), primary_key=True)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    location_id = Column(UUID(as_uuid=True), ForeignKey("locations.id"), nullable=False)
    bin_id = Column(UUID(as_uuid=True), ForeignKey("bins.id"), nullable=True)
    item_id = Column(UUID(as_uuid=True), ForeignKey("items.id"), nullable=False)
    lot_id = Column(UUID(as_uuid=True), ForeignKey("inventory_lots.id"), nullable=True)
    serial_id = Column(UUID(as_uuid=True), ForeignKey("inventory_serials.id"), nullable=True)
    on_hand = Column(Numeric(20, 6), nullable=False, default=0)
    reserved = Column(Numeric(20, 6), nullable=False, default=0)
    blocked = Column(Numeric(20, 6), nullable=False, default=0)
    in_transit = Column(Numeric(20, 6), nullable=False, default=0)
    updated_at = Column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now(),
    )


class InventoryLedger(Base):
    """Immutable, append-only ledger.

    Partitioned by `event_at` (range). Migrations own the partition
    management logic.
    """

    __tablename__ = "inventory_ledger"
    __table_args__ = (
        Index("inventory_ledger_tenant_event_idx", "tenant_id", "event_at"),
        Index(
            "inventory_ledger_location_item_event_idx",
            "tenant_id", "location_id", "item_id", "event_at",
        ),
    )

    id = Column(Integer, primary_key=True, autoincrement=True)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    location_id = Column(UUID(as_uuid=True), ForeignKey("locations.id"), nullable=False)
    item_id = Column(UUID(as_uuid=True), ForeignKey("items.id"), nullable=False)
    bin_id = Column(UUID(as_uuid=True), ForeignKey("bins.id"), nullable=True)
    lot_id = Column(UUID(as_uuid=True), ForeignKey("inventory_lots.id"), nullable=True)
    serial_id = Column(UUID(as_uuid=True), ForeignKey("inventory_serials.id"), nullable=True)
    event_type = Column(String, nullable=False)
    quantity_delta = Column(Numeric(20, 6), nullable=False)
    unit_cost = Column(Numeric(20, 6), nullable=True)
    total_cost = Column(Numeric(20, 6), nullable=True)
    source_type = Column(String, nullable=False)
    source_id = Column(UUID(as_uuid=True), nullable=False)
    source_line_id = Column(UUID(as_uuid=True), nullable=True)
    actor_user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    event_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    idempotency_key = Column(String, nullable=True)


class StockTransfer(Base):
    """Transfer between two locations, optionally in-transit."""

    __tablename__ = "stock_transfers"
    __table_args__ = (
        CheckConstraint(
            "source_location_id <> destination_location_id",
            name="ck_transfers_distinct_locations",
        ),
    )

    id = Column(UUID(as_uuid=True), primary_key=True)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    source_location_id = Column(UUID(as_uuid=True), ForeignKey("locations.id"), nullable=False)
    destination_location_id = Column(UUID(as_uuid=True), ForeignKey("locations.id"), nullable=False)
    status = Column(String, nullable=False)
    in_transit = Column(Boolean, nullable=False, default=False)
    dispatched_at = Column(DateTime(timezone=True), nullable=True)
    received_at = Column(DateTime(timezone=True), nullable=True)


class PickWave(Base):
    __tablename__ = "pick_waves"

    id = Column(UUID(as_uuid=True), primary_key=True)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    location_id = Column(UUID(as_uuid=True), ForeignKey("locations.id"), nullable=False)
    status = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())


class PickTask(Base):
    __tablename__ = "pick_tasks"

    id = Column(UUID(as_uuid=True), primary_key=True)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    wave_id = Column(UUID(as_uuid=True), ForeignKey("pick_waves.id"), nullable=True)
    sales_order_id = Column(UUID(as_uuid=True), nullable=True)
    item_id = Column(UUID(as_uuid=True), ForeignKey("items.id"), nullable=False)
    source_bin_id = Column(UUID(as_uuid=True), ForeignKey("bins.id"), nullable=True)
    lot_id = Column(UUID(as_uuid=True), ForeignKey("inventory_lots.id"), nullable=True)
    serial_id = Column(UUID(as_uuid=True), ForeignKey("inventory_serials.id"), nullable=True)
    requested_qty = Column(Numeric(20, 6), nullable=False)
    picked_qty = Column(Numeric(20, 6), nullable=False, default=0)
    status = Column(String, nullable=False)


class Shipment(Base):
    __tablename__ = "shipments"

    id = Column(UUID(as_uuid=True), primary_key=True)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    source_location_id = Column(UUID(as_uuid=True), ForeignKey("locations.id"), nullable=False)
    status = Column(String, nullable=False)
    carrier = Column(String, nullable=True)
    tracking_number = Column(String, nullable=True)
    dispatched_at = Column(DateTime(timezone=True), nullable=True)


class ReplenishmentPolicy(Base):
    __tablename__ = "replenishment_policies"

    id = Column(UUID(as_uuid=True), primary_key=True)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    location_id = Column(UUID(as_uuid=True), ForeignKey("locations.id"), nullable=False)
    item_id = Column(UUID(as_uuid=True), ForeignKey("items.id"), nullable=False)
    supplier_id = Column(UUID(as_uuid=True), nullable=True)
    min_qty = Column(Numeric(20, 6), nullable=False, default=0)
    max_qty = Column(Numeric(20, 6), nullable=True)
    reorder_point = Column(Numeric(20, 6), nullable=True)
    safety_stock = Column(Numeric(20, 6), nullable=False, default=0)
    lead_time_days = Column(Numeric(10, 2), nullable=False, default=0)
    planning_method = Column(String, nullable=False, default="MIN_MAX")
    active = Column(Boolean, nullable=False, default=True)


class ReorderSuggestion(Base):
    __tablename__ = "reorder_suggestions"

    id = Column(UUID(as_uuid=True), primary_key=True)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    location_id = Column(UUID(as_uuid=True), ForeignKey("locations.id"), nullable=False)
    item_id = Column(UUID(as_uuid=True), ForeignKey("items.id"), nullable=False)
    suggested_qty = Column(Numeric(20, 6), nullable=False)
    reason = Column(Text, nullable=False)
    status = Column(String, nullable=False, default="DRAFT")
    generated_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())


class TransformationOrder(Base):
    """Execution instance of a transformation recipe."""

    __tablename__ = "transformation_orders"
    __table_args__ = (
        CheckConstraint(
            "yield_pct IS NULL OR (yield_pct >= 0 AND yield_pct <= 100)",
            name="ck_transformation_orders_yield_pct",
        ),
    )

    id = Column(UUID(as_uuid=True), primary_key=True)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    location_id = Column(UUID(as_uuid=True), ForeignKey("locations.id"), nullable=False)
    transformation_definition_id = Column(
        UUID(as_uuid=True), ForeignKey("transformation_definitions.id"), nullable=False,
    )
    status = Column(String, nullable=False)
    planned_at = Column(DateTime(timezone=True), nullable=True)
    started_at = Column(DateTime(timezone=True), nullable=True)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    planned_output_qty = Column(Numeric(30, 12), nullable=True)
    actual_output_qty = Column(Numeric(30, 12), nullable=True)
    actual_scrap_qty = Column(Numeric(30, 12), nullable=False, default=0)
    yield_pct = Column(Numeric(12, 6), nullable=True)
    variance_reason = Column(Text, nullable=True)


class TransformationOrderLine(Base):
    __tablename__ = "transformation_order_lines"
    __table_args__ = (
        CheckConstraint(
            "line_type IN ('INPUT','OUTPUT','SCRAP')",
            name="ck_transformation_order_lines_type",
        ),
    )

    id = Column(UUID(as_uuid=True), primary_key=True)
    transformation_order_id = Column(
        UUID(as_uuid=True), ForeignKey("transformation_orders.id"), nullable=False,
    )
    line_type = Column(String, nullable=False)
    item_id = Column(UUID(as_uuid=True), ForeignKey("items.id"), nullable=False)
    item_uom_id = Column(UUID(as_uuid=True), ForeignKey("item_uoms.id"), nullable=False)
    planned_qty = Column(Numeric(30, 12), nullable=True)
    actual_qty = Column(Numeric(30, 12), nullable=False)
    base_quantity = Column(Numeric(30, 12), nullable=False)
    lot_id = Column(UUID(as_uuid=True), ForeignKey("inventory_lots.id"), nullable=True)
    serial_id = Column(UUID(as_uuid=True), ForeignKey("inventory_serials.id"), nullable=True)
