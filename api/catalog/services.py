"""Application services for catalog.

ARCHITECTURE NOTE: The catalog service is the only place that knows
the rules of item creation, UOM matrix construction, transformation
recipe versioning, and barcode aliasing.
"""

from decimal import Decimal

from .schemas import (
    ItemBarcodeCreate,
    ItemCreate,
    ItemImportRequest,
    ItemUpdate,
    TransformationDefinitionCreate,
    UomTypeCreate,
)


class ItemService:
    """Item master lifecycle."""

    async def create_item(self, tenant_id: str, command: ItemCreate) -> str:
        """Create an item with its UOM matrix and barcode aliases.

        TODO(implementation):
        - Validate SKU uniqueness.
        - Validate exactly one BASE item_uom; the BASE row must have
          base_quantity = 1 and reference the same uom as `base_uom_id`.
        - Validate UOM `dimension` consistency for conversions.
        - Enforce tenant-level price-list / cost templates if needed.
        - Emit `catalog.item.created` outbox event.
        - Return the item ID.
        """
        raise NotImplementedError

    async def update_item(self, item_id: str, command: ItemUpdate) -> None:
        """Update a mutable item field. Audit each change.

        TODO(implementation):
        - Reject archived_at changes if the item has open stock.
        - Emit `catalog.item.updated` outbox event.
        """
        raise NotImplementedError

    async def archive_item(self, item_id: str, reason: str) -> None:
        """Archive an item so it cannot be newly transacted.

        TODO(implementation):
        - Reject if any open documents reference the item.
        - Emit `catalog.item.archived` outbox event.
        """
        raise NotImplementedError

    async def add_barcode(self, item_id: str, command: ItemBarcodeCreate) -> str:
        """Attach a barcode alias.

        TODO(implementation):
        - Validate barcode uniqueness within the tenant.
        - Emit `catalog.item.barcode.added` outbox event.
        """
        raise NotImplementedError

    async def list_stock_for_item(self, item_id: str) -> dict[str, object]:
        """Return location/bin/lot breakdown of on-hand stock."""
        raise NotImplementedError

    async def import_items(self, tenant_id: str, request: ItemImportRequest) -> str:
        """Kick off an async item import.

        TODO(implementation):
        - Write a staging row.
        - Enqueue a `catalog.import.process` job.
        - Return the import job ID.
        """
        raise NotImplementedError


class UomService:
    """UOM catalog and conversions."""

    async def create_uom(self, tenant_id: str, command: UomTypeCreate) -> str:
        """Create a new UOM definition.

        TODO(implementation):
        - Validate `dimension` is one of allowed values.
        - Reject overlap with system UOMs.
        """
        raise NotImplementedError

    async def convert_to_base(
        self, item_id: str, from_uom_id: str, quantity: Decimal
    ) -> Decimal:
        """Convert a quantity in a commercial UOM to the item's base UOM.

        TODO(implementation):
        - Resolve `item_uoms.base_quantity` for the source UOM.
        - Apply rounding policy defined for the (item, UOM) pair.
        - Reject if conversion exceeds precision / dimension rules.
        """
        raise NotImplementedError


class TransformationService:
    """Manages transformation recipes and execution plans.

    Execution itself happens in `api/inventory/services.py` so that
    ledger writes and outbox events are atomic with stock mutation.
    """

    async def create_definition(
        self, tenant_id: str, command: TransformationDefinitionCreate
    ) -> str:
        """Create a new transformation definition (a versioned recipe).

        TODO(implementation):
        - Validate inputs and outputs reference the same tenant.
        - Validate distinct item identities (input != output for the
          same recipe line).
        - Emit `catalog.transformation.defined` outbox event.
        """
        raise NotImplementedError

    async def list_definitions(self, tenant_id: str) -> list[dict[str, object]]:
        raise NotImplementedError
