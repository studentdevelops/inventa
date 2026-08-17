"""SQLAlchemy ORM models for organization.

ARCHITECTURE NOTE: Tenant is the root of the tenancy hierarchy.
A retail shop, wholesale warehouse, or production plant is a
`Location` inside the tenant, NOT a separate tenant. This is a
critical architectural invariant.
"""

from sqlalchemy import (
    CheckConstraint,
    Column,
    DateTime,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID

from ..shared.db import Base


class Tenant(Base):
    """Root tenancy record."""

    __tablename__ = "tenants"

    id = Column(UUID(as_uuid=True), primary_key=True)
    legal_name = Column(String, nullable=False)
    display_name = Column(String, nullable=False)
    default_currency = Column(String(3), nullable=False)
    timezone = Column(String, nullable=False)
    status = Column(
        String, nullable=False, default="trial",
    )
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True), nullable=False, server_default=func.now(), onupdate=func.now(),
    )


class Domain(Base):
    """Catalog of commercial domains."""

    __tablename__ = "domains"

    id = Column(Integer, primary_key=True, autoincrement=True)
    code = Column(String, unique=True, nullable=False)  # retail | wholesale | producer
    name = Column(String, nullable=False)


class TenantDomain(Base):
    """Domains enabled for a tenant."""

    __tablename__ = "tenant_domains"
    __table_args__ = (
        UniqueConstraint("tenant_id", "domain_id", name="uq_tenant_domains"),
    )

    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), primary_key=True)
    domain_id = Column(Integer, ForeignKey("domains.id"), primary_key=True)
    enabled_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())


class Location(Base):
    """A logical site: store, warehouse, plant, hub, or virtual."""

    __tablename__ = "locations"
    __table_args__ = (
        CheckConstraint(
            "type IN ('store','warehouse','plant','hub','virtual')",
            name="ck_locations_type",
        ),
        UniqueConstraint("tenant_id", "code", name="uq_locations_tenant_code"),
        Index("ix_locations_tenant", "tenant_id"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    domain_id = Column(Integer, ForeignKey("domains.id"), nullable=True)
    code = Column(String, nullable=False)
    name = Column(String, nullable=False)
    type = Column(String, nullable=False)
    status = Column(String, nullable=False, default="active")
    timezone = Column(String, nullable=True)
    address_json = Column(JSONB, nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())


class Bin(Base):
    """Sub-location storage position."""

    __tablename__ = "bins"
    __table_args__ = (
        UniqueConstraint("location_id", "code", name="uq_bins_location_code"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True)
    location_id = Column(UUID(as_uuid=True), ForeignKey("locations.id"), nullable=False)
    code = Column(String, nullable=False)
    name = Column(String, nullable=True)
