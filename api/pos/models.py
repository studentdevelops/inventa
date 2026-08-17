"""SQLAlchemy ORM models for POS."""

from sqlalchemy import (
    CheckConstraint,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID

from ..shared.db import Base


class PosRegister(Base):
    __tablename__ = "pos_registers"

    id = Column(UUID(as_uuid=True), primary_key=True)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    location_id = Column(UUID(as_uuid=True), ForeignKey("locations.id"), nullable=False)
    code = Column(String, nullable=False)
    name = Column(String, nullable=False)
    status = Column(String, nullable=False, default="active")


class PosSession(Base):
    __tablename__ = "pos_sessions"
    __table_args__ = (
        CheckConstraint(
            "status IN ('OPEN','CLOSED','REOPENED','LOCKED')",
            name="ck_pos_sessions_status",
        ),
    )

    id = Column(UUID(as_uuid=True), primary_key=True)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    location_id = Column(UUID(as_uuid=True), ForeignKey("locations.id"), nullable=False)
    register_id = Column(UUID(as_uuid=True), ForeignKey("pos_registers.id"), nullable=False)
    cashier_user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    opening_cash = Column(Numeric(20, 6), nullable=False, default=0)
    counted_cash = Column(Numeric(20, 6), nullable=True)
    status = Column(String, nullable=False, default="OPEN")
    opened_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    closed_at = Column(DateTime(timezone=True), nullable=True)


class PosTransaction(Base):
    """A locally-captured transaction (online or offline)."""

    __tablename__ = "pos_transactions"

    id = Column(UUID(as_uuid=True), primary_key=True)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    pos_session_id = Column(UUID(as_uuid=True), ForeignKey("pos_sessions.id"), nullable=False)
    client_transaction_id = Column(UUID(as_uuid=True), nullable=False)
    client_sequence = Column(Integer, nullable=False)
    operation = Column(String, nullable=False)  # SALE_POST | RETURN | TENDER
    payload = Column(JSONB, nullable=False)
    catalog_version = Column(Integer, nullable=True)
    idempotency_key = Column(String, nullable=False)
    status = Column(String, nullable=False, default="PENDING")
    posted_sales_invoice_id = Column(UUID(as_uuid=True), nullable=True)
    conflict_code = Column(String, nullable=True)
    conflict_details = Column(JSONB, nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    synced_at = Column(DateTime(timezone=True), nullable=True)


class OfflineSyncReceipt(Base):
    """Server-side record of every accepted offline transaction."""

    __tablename__ = "offline_sync_receipts"
    __table_args__ = (
        CheckConstraint(
            "status IN ('ACCEPTED','CONFLICT','QUARANTINED')",
            name="ck_offline_sync_receipts_status",
        ),
    )

    id = Column(UUID(as_uuid=True), primary_key=True)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    location_id = Column(UUID(as_uuid=True), ForeignKey("locations.id"), nullable=False)
    client_transaction_id = Column(UUID(as_uuid=True), nullable=False)
    idempotency_key = Column(String, nullable=False)
    operation = Column(String, nullable=False)
    status = Column(String, nullable=False)
    server_result = Column(JSONB, nullable=True)
    conflict_code = Column(String, nullable=True)
    received_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
