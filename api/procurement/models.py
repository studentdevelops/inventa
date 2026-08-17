"""SQLAlchemy ORM models for procurement."""

from sqlalchemy import (
    CheckConstraint,
    Column,
    Date,
    DateTime,
    ForeignKey,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import UUID

from ..shared.db import Base


class Supplier(Base):
    __tablename__ = "suppliers"

    id = Column(UUID(as_uuid=True), primary_key=True)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    name = Column(String, nullable=False)
    external_ref = Column(String, nullable=True)


class PurchaseOrder(Base):
    __tablename__ = "purchase_orders"

    id = Column(UUID(as_uuid=True), primary_key=True)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    supplier_id = Column(UUID(as_uuid=True), ForeignKey("suppliers.id"), nullable=False)
    destination_location_id = Column(UUID(as_uuid=True), ForeignKey("locations.id"), nullable=False)
    status = Column(String, nullable=False)
    order_date = Column(Date, nullable=False)
    expected_date = Column(Date, nullable=True)


class PurchaseOrderLine(Base):
    __tablename__ = "purchase_order_lines"

    id = Column(UUID(as_uuid=True), primary_key=True)
    purchase_order_id = Column(
        UUID(as_uuid=True), ForeignKey("purchase_orders.id"), nullable=False,
    )
    item_id = Column(UUID(as_uuid=True), ForeignKey("items.id"), nullable=False)
    item_uom_id = Column(UUID(as_uuid=True), ForeignKey("item_uoms.id"), nullable=False)
    ordered_qty = Column(Numeric(20, 6), nullable=False)
    base_quantity = Column(Numeric(20, 6), nullable=False)
    unit_cost = Column(Numeric(20, 6), nullable=False)
    tax_rate = Column(Numeric(8, 4), nullable=False, default=0)


class PurchaseInvoice(Base):
    __tablename__ = "purchase_invoices"

    id = Column(UUID(as_uuid=True), primary_key=True)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    supplier_id = Column(UUID(as_uuid=True), ForeignKey("suppliers.id"), nullable=False)
    source_file_id = Column(UUID(as_uuid=True), nullable=True)
    invoice_number = Column(String, nullable=True)
    invoice_date = Column(Date, nullable=True)
    payment_type = Column(String, nullable=True)
    status = Column(String, nullable=False)


class PurchaseInvoiceLine(Base):
    __tablename__ = "purchase_invoice_lines"
    __table_args__ = (
        CheckConstraint(
            "review_status IN ('PENDING','CONFIRMED','REJECTED')",
            name="ck_purchase_invoice_lines_review_status",
        ),
    )

    id = Column(UUID(as_uuid=True), primary_key=True)
    purchase_invoice_id = Column(
        UUID(as_uuid=True), ForeignKey("purchase_invoices.id"), nullable=False,
    )
    item_id = Column(UUID(as_uuid=True), ForeignKey("items.id"), nullable=False)
    item_uom_id = Column(UUID(as_uuid=True), ForeignKey("item_uoms.id"), nullable=False)
    quantity = Column(Numeric(20, 6), nullable=False)
    base_quantity = Column(Numeric(20, 6), nullable=False)
    unit_cost = Column(Numeric(20, 6), nullable=False)
    discount = Column(Numeric(20, 6), nullable=False, default=0)
    tax = Column(Numeric(20, 6), nullable=False, default=0)
    source_description = Column(Text, nullable=True)
    parse_confidence = Column(Numeric(4, 3), nullable=True)
    review_status = Column(String, nullable=False, default="PENDING")
