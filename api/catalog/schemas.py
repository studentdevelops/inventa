"""Pydantic schemas for catalog."""

from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class UomTypeCreate(BaseModel):
    code: str
    name: str
    dimension: str  # mass | volume | count | length | area


class UomTypeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    code: str
    name: str
    dimension: str


class ItemCreate(BaseModel):
    sku: str
    name: str
    category_id: str | None = None
    base_uom_id: str
    track_mode: str = "none"  # none | batch | serial
    item_type: str = "STOCK"
    variable_weight: bool = False
    pricing_uom_id: str | None = None
    weight_barcode_scheme: str | None = None
    tax_code: str | None = None
    additional_uoms: list["ItemUomCreate"] = Field(default_factory=list)
    barcodes: list[str] = Field(default_factory=list)


class ItemUomCreate(BaseModel):
    uom_id: str
    role: str  # PURCHASE | SALES | INVENTORY | PACKAGING
    base_quantity: Decimal
    is_default_purchase: bool = False
    is_default_sales: bool = False
    is_variable_weight: bool = False


class ItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    sku: str
    name: str
    base_uom_id: str
    track_mode: str
    item_type: str
    variable_weight: bool
    status: str
    archived_at: datetime | None


class ItemUpdate(BaseModel):
    name: str | None = None
    category_id: str | None = None
    pricing_uom_id: str | None = None
    tax_code: str | None = None
    status: str | None = None
    archived_at: datetime | None = None


class ItemBarcodeCreate(BaseModel):
    barcode: str
    barcode_type: str | None = None


class TransformationDefinitionCreate(BaseModel):
    code: str
    name: str
    inputs: list["TransformationInputCreate"]
    outputs: list["TransformationOutputCreate"]


class TransformationInputCreate(BaseModel):
    item_id: str
    item_uom_id: str
    quantity: Decimal
    is_optional: bool = False
    scrap_expected_pct: Decimal = Decimal("0")


class TransformationOutputCreate(BaseModel):
    item_id: str
    item_uom_id: str
    quantity: Decimal
    is_primary_output: bool = False


class ItemImportRequest(BaseModel):
    """Async-import envelope."""

    file_id: str
    mode: str = "merge"  # merge | replace


ItemCreate.model_rebuild()
TransformationDefinitionCreate.model_rebuild()
