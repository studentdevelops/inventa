"""FastAPI router for catalog."""

from fastapi import APIRouter, status

from .schemas import (
    ItemBarcodeCreate,
    ItemCreate,
    ItemImportRequest,
    ItemOut,
    ItemUpdate,
    TransformationDefinitionCreate,
    UomTypeCreate,
    UomTypeOut,
)


router = APIRouter(prefix="/v1", tags=["catalog"])


@router.post("/items", response_model=ItemOut, status_code=status.HTTP_201_CREATED)
async def create_item(payload: ItemCreate) -> ItemOut:
    raise NotImplementedError


@router.get("/items", response_model=list[ItemOut])
async def list_items() -> list[ItemOut]:
    raise NotImplementedError


@router.get("/items/{item_id}", response_model=ItemOut)
async def get_item(item_id: str) -> ItemOut:
    raise NotImplementedError


@router.patch("/items/{item_id}", response_model=ItemOut)
async def update_item(item_id: str, payload: ItemUpdate) -> ItemOut:
    raise NotImplementedError


@router.post("/items/import", status_code=status.HTTP_202_ACCEPTED)
async def import_items(payload: ItemImportRequest) -> dict[str, str]:
    raise NotImplementedError


@router.post("/items/{item_id}/barcodes", status_code=status.HTTP_201_CREATED)
async def add_barcode(item_id: str, payload: ItemBarcodeCreate) -> dict[str, str]:
    raise NotImplementedError


@router.get("/items/{item_id}/stock", response_model=dict)
async def get_item_stock(item_id: str) -> dict:
    raise NotImplementedError


@router.post("/uom-types", response_model=UomTypeOut, status_code=status.HTTP_201_CREATED)
async def create_uom(payload: UomTypeCreate) -> UomTypeOut:
    raise NotImplementedError


@router.post(
    "/transformation-definitions",
    response_model=dict,
    status_code=status.HTTP_201_CREATED,
)
async def create_transformation_definition(
    payload: TransformationDefinitionCreate,
) -> dict:
    raise NotImplementedError
