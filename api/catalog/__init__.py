"""Catalog bounded context.

ARCHITECTURE NOTE: Owns:
- `uom_types`           (UOM catalog: EA, BOX, KG, ...)
- `uom_conversions`     (effective-dated conversions)
- `item_categories`
- `items`               (SKU master)
- `item_barcodes`       (alias barcodes)
- `item_uoms`           (per-item UOM matrix; one row is BASE)
- `bundles`             (kit / bundle definitions)
- `transformation_definitions`
- `transformation_inputs`
- `transformation_outputs`

Items are tenant-scoped. UOM reservations normalize to base UOM
BEFORE the inventory ledger is written. Transformation is NOT a
UOM conversion — it consumes one item and produces a different item.
"""

from . import models, repositories, schemas, services, routes

__all__ = ["models", "repositories", "schemas", "services", "routes"]
