"""SQLAlchemy ORM models for compliance."""

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import JSONB, UUID

from ..shared.db import Base


class TaxRegistration(Base):
    """A tenant's tax registration in a jurisdiction."""

    __tablename__ = "tax_registrations"

    id = Column(UUID(as_uuid=True), primary_key=True)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    location_id = Column(UUID(as_uuid=True), ForeignKey("locations.id"), nullable=True)
    jurisdiction_code = Column(String, nullable=False)
    registration_type = Column(String, nullable=False)
    registration_number = Column(String, nullable=False)
    active = Column(Boolean, nullable=False, default=True)


class TaxRuleset(Base):
    """Versioned tax rules per jurisdiction."""

    __tablename__ = "tax_rulesets"
    __table_args__ = (
        CheckConstraint(
            "effective_to IS NULL OR effective_to > effective_from",
            name="ck_tax_rulesets_window",
        ),
    )

    id = Column(UUID(as_uuid=True), primary_key=True)
    jurisdiction_code = Column(String, nullable=False)
    version = Column(String, nullable=False)
    effective_from = Column(DateTime(timezone=True), nullable=False)
    effective_to = Column(DateTime(timezone=True), nullable=True)
    rules_json = Column(JSONB, nullable=False)


class EInvoiceSubmission(Base):
    __tablename__ = "e_invoice_submissions"
    __table_args__ = (
        UniqueConstraint("provider_code", "submission_key", name="uq_e_invoice_submission_key"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    document_type = Column(String, nullable=False)
    document_id = Column(UUID(as_uuid=True), nullable=False)
    jurisdiction_code = Column(String, nullable=False)
    provider_code = Column(String, nullable=False)
    submission_key = Column(String, nullable=False)
    status = Column(String, nullable=False)
    request_payload = Column(JSONB, nullable=True)
    response_payload = Column(JSONB, nullable=True)
    government_reference = Column(String, nullable=True)
    submitted_at = Column(DateTime(timezone=True), nullable=True)
    cleared_at = Column(DateTime(timezone=True), nullable=True)
    last_error_code = Column(String, nullable=True)
    last_error_message = Column(Text, nullable=True)
    retry_count = Column(Integer, nullable=False, default=0)


class TransportComplianceDocument(Base):
    """E-way bill / transport document."""

    __tablename__ = "transport_compliance_documents"

    id = Column(UUID(as_uuid=True), primary_key=True)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    source_document_type = Column(String, nullable=False)
    source_document_id = Column(UUID(as_uuid=True), nullable=False)
    jurisdiction_code = Column(String, nullable=False)
    document_number = Column(String, nullable=True)
    status = Column(String, nullable=False)
    carrier_name = Column(String, nullable=True)
    vehicle_number = Column(String, nullable=True)
    payload = Column(JSONB, nullable=True)
    response = Column(JSONB, nullable=True)
