"""SQLAlchemy ORM models for billing."""

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID

from ..shared.db import Base


class Plan(Base):
    __tablename__ = "plans"
    __table_args__ = (
        CheckConstraint(
            "tier IN (1, 2, 3)",
            name="ck_plans_tier",
        ),
    )

    id = Column(UUID(as_uuid=True), primary_key=True)
    code = Column(String, unique=True, nullable=False)
    name = Column(String, nullable=False)
    tier = Column(Integer, nullable=False)
    billing_interval = Column(String, nullable=False)
    active = Column(Boolean, nullable=False, default=True)


class PlanEntitlement(Base):
    """Static entitlement grants from a plan."""

    __tablename__ = "plan_entitlements"

    plan_id = Column(UUID(as_uuid=True), ForeignKey("plans.id"), primary_key=True)
    key = Column(String, primary_key=True)
    value_json = Column(JSONB, nullable=False)


class AddOn(Base):
    __tablename__ = "add_ons"

    id = Column(UUID(as_uuid=True), primary_key=True)
    code = Column(String, unique=True, nullable=False)
    name = Column(String, nullable=False)
    pricing_model = Column(String, nullable=False)  # quantity | feature | usage | support
    active = Column(Boolean, nullable=False, default=True)


class Subscription(Base):
    __tablename__ = "subscriptions"

    id = Column(UUID(as_uuid=True), primary_key=True)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    status = Column(String, nullable=False)
    current_period_start = Column(DateTime(timezone=True), nullable=False)
    current_period_end = Column(DateTime(timezone=True), nullable=False)
    provider_customer_id = Column(String, nullable=True)
    provider_subscription_id = Column(String, nullable=True)


class SubscriptionLine(Base):
    __tablename__ = "subscription_lines"

    id = Column(UUID(as_uuid=True), primary_key=True)
    subscription_id = Column(UUID(as_uuid=True), ForeignKey("subscriptions.id"), nullable=False)
    plan_id = Column(UUID(as_uuid=True), ForeignKey("plans.id"), nullable=True)
    add_on_id = Column(UUID(as_uuid=True), ForeignKey("add_ons.id"), nullable=True)
    quantity = Column(Numeric(20, 6), nullable=False, default=1)
    unit_price = Column(Numeric(20, 6), nullable=False)
    effective_from = Column(DateTime(timezone=True), nullable=False)
    effective_to = Column(DateTime(timezone=True), nullable=True)


class EntitlementSnapshot(Base):
    __tablename__ = "entitlement_snapshots"
    __table_args__ = (
        UniqueConstraint("tenant_id", "version", name="uq_entitlement_snapshots_version"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    version = Column(Integer, nullable=False)
    snapshot = Column(JSONB, nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())


class EntitlementChangeEvent(Base):
    """Audit trail of entitlement version transitions."""

    __tablename__ = "entitlement_change_events"

    id = Column(UUID(as_uuid=True), primary_key=True)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    source_billing_event_id = Column(UUID(as_uuid=True), nullable=True)
    change_type = Column(String, nullable=False)
    before_snapshot = Column(JSONB, nullable=True)
    after_snapshot = Column(JSONB, nullable=False)
    effective_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())


class BillingEvent(Base):
    """Idempotent ingestion record for provider webhooks."""

    __tablename__ = "billing_events"
    __table_args__ = (
        UniqueConstraint("tenant_id", "external_event_id", name="uq_billing_events_external"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    event_type = Column(String, nullable=False)
    external_event_id = Column(String, nullable=True)
    payload = Column(JSONB, nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())


class UsageCounter(Base):
    __tablename__ = "usage_counters"

    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), primary_key=True)
    meter_key = Column(String, primary_key=True)
    period_start = Column(DateTime(timezone=True), primary_key=True)
    period_end = Column(DateTime(timezone=True), nullable=False)
    quantity = Column(Numeric(20, 6), nullable=False, default=0)
    updated_at = Column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now(),
    )


class BillingInvoice(Base):
    """Local mirror of the provider invoice with line-level detail."""

    __tablename__ = "billing_invoices"

    id = Column(UUID(as_uuid=True), primary_key=True)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    provider_invoice_id = Column(String, nullable=True)
    number = Column(String, nullable=False)
    issued_at = Column(DateTime(timezone=True), nullable=False)
    currency = Column(String, nullable=False)
    total = Column(Numeric(20, 6), nullable=False)
    raw_payload = Column(JSONB, nullable=True)
