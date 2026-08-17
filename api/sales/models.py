"""SQLAlchemy ORM models for sales."""

from sqlalchemy import (
    CheckConstraint,
    Column,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import UUID

from ..shared.db import Base


class Customer(Base):
    __tablename__ = "customers"

    id = Column(UUID(as_uuid=True), primary_key=True)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    name = Column(String, nullable=False)
    credit_limit = Column(Numeric(20, 6), nullable=False, default=0)
    payment_terms_days = Column(Integer, nullable=False, default=0)


class SalesInvoice(Base):
    __tablename__ = "sales_invoices"
    __table_args__ = (
        UniqueConstraint("tenant_id", "invoice_number", name="uq_sales_invoices_tenant_no"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    customer_id = Column(UUID(as_uuid=True), ForeignKey("customers.id"), nullable=True)
    location_id = Column(UUID(as_uuid=True), ForeignKey("locations.id"), nullable=False)
    invoice_number = Column(String, nullable=False)
    status = Column(String, nullable=False)
    payment_status = Column(String, nullable=False)
    total = Column(Numeric(20, 6), nullable=False, default=0)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())


class SalesInvoiceLine(Base):
    __tablename__ = "sales_invoice_lines"

    id = Column(UUID(as_uuid=True), primary_key=True)
    sales_invoice_id = Column(
        UUID(as_uuid=True), ForeignKey("sales_invoices.id"), nullable=False,
    )
    item_id = Column(UUID(as_uuid=True), ForeignKey("items.id"), nullable=False)
    item_uom_id = Column(UUID(as_uuid=True), ForeignKey("item_uoms.id"), nullable=False)
    quantity = Column(Numeric(20, 6), nullable=False)
    base_quantity = Column(Numeric(20, 6), nullable=False)
    unit_price = Column(Numeric(20, 6), nullable=False)
    discount = Column(Numeric(20, 6), nullable=False, default=0)
    tax = Column(Numeric(20, 6), nullable=False, default=0)
    actual_weight = Column(Numeric(20, 6), nullable=True)
    measured_uom_id = Column(UUID(as_uuid=True), ForeignKey("uom_types.id"), nullable=True)
    source_barcode_payload = Column(Text, nullable=True)
    measurement_source = Column(String, nullable=True)


class SalesReturn(Base):
    __tablename__ = "sales_returns"

    id = Column(UUID(as_uuid=True), primary_key=True)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    sales_invoice_id = Column(UUID(as_uuid=True), ForeignKey("sales_invoices.id"), nullable=False)
    reason = Column(Text, nullable=False)
    condition_code = Column(String, nullable=False)  # sellable | damaged | quarantine | scrap
    refund_status = Column(String, nullable=False)
    stock_disposition = Column(String, nullable=False)


class Payment(Base):
    __tablename__ = "payments"
    __table_args__ = (
        UniqueConstraint("tenant_id", "external_event_id", name="uq_payments_external_event_id"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    document_type = Column(String, nullable=False)
    document_id = Column(UUID(as_uuid=True), nullable=False)
    method = Column(String, nullable=False)
    amount = Column(Numeric(20, 6), nullable=False)
    status = Column(String, nullable=False)
    provider_ref = Column(String, nullable=True)
    external_event_id = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
