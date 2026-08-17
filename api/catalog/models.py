"""SQLAlchemy ORM models for catalog.

ARCHITECTURE NOTE: Ordering of tables matters for migrations. UOM
catalog must be created before `items` because `items.base_uom_id`
is a FK to `uom_types`. The migration order is documented in
`api/migrations/versions/` by file name.
"""

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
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


class UomType(Base):
    """Catalog of units of measure."""

    __tablename__ = "uom_types"
    __table_args__ = (
        UniqueConstraint("tenant_id", "code", name="uq_uom_types_tenant_code"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True)
    tenant_id = Column(UUID(as_uuid=True), nullable=True)  # null = system UOM
    code = Column(String, nullable=False)
    name = Column(String, nullable=False)
    dimension = Column(String, nullable=False)  # mass | volume | count | length | area
    is_system = Column(Boolean, nullable=False, default=False)


class UomConversion(Base):
    """Effective-dated conversion between two item-UOMs."""

    __tablename__ = "uom_conversions"
    __table_args__ = (
        CheckConstraint("from_item_uom_id <> to_item_uom_id", name="ck_uom_conv_distinct"),
        CheckConstraint("factor > 0", name="ck_uom_conv_factor_positive"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True)
    tenant_id = Column(UUID(as_uuid=True), nullable=False)
    item_id = Column(UUID(as_uuid=True), ForeignKey("items.id"), nullable=False)
    from_item_uom_id = Column(UUID(as_uuid=True), nullable=False)
    to_item_uom_id = Column(UUID(as_uuid=True), nullable=False)
    factor = Column(Numeric(30, 12), nullable=False)
    effective_from = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    effective_to = Column(DateTime(timezone=True), nullable=True)


class ItemCategory(Base):
    __tablename__ = "item_categories"

    id = Column(UUID(as_uuid=True), primary_key=True)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    name = Column(String, nullable=False)


class Item(Base):
    """SKU master row."""

    __tablename__ = "items"
    __table_args__ = (
        CheckConstraint(
            "track_mode IN ('none','batch','serial')",
            name="ck_items_track_mode",
        ),
        CheckConstraint(
            "item_type IN ('STOCK','SERVICE','RAW_MATERIAL','FINISHED_GOOD','PACKAGING','BUNDLE')",
            name="ck_items_item_type",
        ),
        UniqueConstraint("tenant_id", "sku", name="uq_items_tenant_sku"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    sku = Column(String, nullable=False)
    name = Column(String, nullable=False)
    category_id = Column(UUID(as_uuid=True), ForeignKey("item_categories.id"), nullable=True)
    base_uom_id = Column(UUID(as_uuid=True), ForeignKey("uom_types.id"), nullable=False)
    track_mode = Column(String, nullable=False, default="none")
    item_type = Column(String, nullable=False, default="STOCK")
    variable_weight = Column(Boolean, nullable=False, default=False)
    pricing_uom_id = Column(UUID(as_uuid=True), ForeignKey("uom_types.id"), nullable=True)
    weight_barcode_scheme = Column(String, nullable=True)
    tax_code = Column(String, nullable=True)
    status = Column(String, nullable=False, default="active")
    archived_at = Column(DateTime(timezone=True), nullable=True)


class ItemBarcode(Base):
    """Alias barcodes that resolve to an item."""

    __tablename__ = "item_barcodes"
    __table_args__ = (
        UniqueConstraint("tenant_id", "barcode", name="uq_item_barcodes_tenant_barcode"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True)
    tenant_id = Column(UUID(as_uuid=True), nullable=False)
    item_id = Column(UUID(as_uuid=True), ForeignKey("items.id"), nullable=False)
    barcode = Column(String, nullable=False)
    barcode_type = Column(String, nullable=True)


class ItemUom(Base):
    """Per-item UOM matrix. Exactly one row has `role = 'BASE'`."""

    __tablename__ = "item_uoms"
    __table_args__ = (
        CheckConstraint(
            "role IN ('BASE','PURCHASE','SALES','INVENTORY','PACKAGING')",
            name="ck_item_uoms_role",
        ),
        CheckConstraint(
            "base_quantity > 0",
            name="ck_item_uoms_base_quantity_positive",
        ),
        CheckConstraint(
            "(role = 'BASE' AND base_quantity = 1) OR role <> 'BASE'",
            name="ck_item_uoms_base_qty_one",
        ),
        UniqueConstraint("tenant_id", "item_id", "uom_id", name="uq_item_uoms"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True)
    tenant_id = Column(UUID(as_uuid=True), nullable=False)
    item_id = Column(UUID(as_uuid=True), ForeignKey("items.id"), nullable=False)
    uom_id = Column(UUID(as_uuid=True), ForeignKey("uom_types.id"), nullable=False)
    role = Column(String, nullable=False)
    base_quantity = Column(Numeric(30, 12), nullable=False)
    is_default_purchase = Column(Boolean, nullable=False, default=False)
    is_default_sales = Column(Boolean, nullable=False, default=False)
    is_variable_weight = Column(Boolean, nullable=False, default=False)
    package_barcode_prefix = Column(String, nullable=True)


class TransformationDefinition(Base):
    """Reusable recipe for product transformation."""

    __tablename__ = "transformation_definitions"
    __table_args__ = (
        UniqueConstraint("tenant_id", "code", "version", name="uq_trans_def_tenant_code_version"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True)
    tenant_id = Column(UUID(as_uuid=True), ForeignKey("tenants.id"), nullable=False)
    code = Column(String, nullable=False)
    name = Column(String, nullable=False)
    status = Column(String, nullable=False, default="active")
    version = Column(Integer, nullable=False, default=1)
    effective_from = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    effective_to = Column(DateTime(timezone=True), nullable=True)


class TransformationInput(Base):
    __tablename__ = "transformation_inputs"

    id = Column(UUID(as_uuid=True), primary_key=True)
    transformation_definition_id = Column(
        UUID(as_uuid=True), ForeignKey("transformation_definitions.id"), nullable=False,
    )
    item_id = Column(UUID(as_uuid=True), ForeignKey("items.id"), nullable=False)
    item_uom_id = Column(UUID(as_uuid=True), ForeignKey("item_uoms.id"), nullable=False)
    quantity = Column(Numeric(30, 12), nullable=False)
    is_optional = Column(Boolean, nullable=False, default=False)
    scrap_expected_pct = Column(Numeric(8, 4), nullable=False, default=0)


class TransformationOutput(Base):
    __tablename__ = "transformation_outputs"

    id = Column(UUID(as_uuid=True), primary_key=True)
    transformation_definition_id = Column(
        UUID(as_uuid=True), ForeignKey("transformation_definitions.id"), nullable=False,
    )
    item_id = Column(UUID(as_uuid=True), ForeignKey("items.id"), nullable=False)
    item_uom_id = Column(UUID(as_uuid=True), ForeignKey("item_uoms.id"), nullable=False)
    quantity = Column(Numeric(30, 12), nullable=False)
    is_primary_output = Column(Boolean, nullable=False, default=False)
