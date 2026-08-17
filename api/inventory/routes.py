"""FastAPI router for inventory."""

from fastapi import APIRouter, status

from .schemas import (
    AdjustmentCreate,
    AvailabilityQuery,
    AvailabilityResult,
    InventoryBalanceOut,
    InventoryLedgerEntryOut,
    ReplenishmentPolicyCreate,
    ReorderSuggestionOut,
    StockCountCreate,
    TransferCreate,
    TransferDispatchCommand,
    TransferReceiveCommand,
    TransformationExecuteCommand,
)


router = APIRouter(prefix="/v1/inventory", tags=["inventory"])


@router.get("/balances", response_model=list[InventoryBalanceOut])
async def list_balances() -> list[InventoryBalanceOut]:
    raise NotImplementedError


@router.get("/ledger", response_model=list[InventoryLedgerEntryOut])
async def list_ledger() -> list[InventoryLedgerEntryOut]:
    raise NotImplementedError


@router.post("/receipts", status_code=status.HTTP_201_CREATED)
async def create_receipt(payload: dict) -> dict:
    raise NotImplementedError


@router.get("/receipts/{receipt_id}", response_model=dict)
async def get_receipt(receipt_id: str) -> dict:
    raise NotImplementedError


@router.post("/adjustments", status_code=status.HTTP_201_CREATED)
async def create_adjustment(payload: AdjustmentCreate) -> dict:
    raise NotImplementedError


@router.post("/counts", status_code=status.HTTP_201_CREATED)
async def create_count(payload: StockCountCreate) -> dict:
    raise NotImplementedError


@router.post("/transfers", status_code=status.HTTP_201_CREATED)
async def create_transfer(payload: TransferCreate) -> dict:
    raise NotImplementedError


@router.post("/transfers/{transfer_id}/dispatch", status_code=status.HTTP_202_ACCEPTED)
async def dispatch_transfer(transfer_id: str, payload: TransferDispatchCommand) -> dict:
    raise NotImplementedError


@router.post("/transfers/{transfer_id}/receive", status_code=status.HTTP_202_ACCEPTED)
async def receive_transfer(transfer_id: str, payload: TransferReceiveCommand) -> dict:
    raise NotImplementedError


@router.get("/availability", response_model=list[AvailabilityResult])
async def get_availability(payload: AvailabilityQuery) -> list[AvailabilityResult]:
    raise NotImplementedError


@router.post("/transformations/execute", status_code=status.HTTP_201_CREATED)
async def execute_transformation(payload: TransformationExecuteCommand) -> dict:
    raise NotImplementedError


@router.post("/replenishment/policies", status_code=status.HTTP_201_CREATED)
async def upsert_policy(payload: ReplenishmentPolicyCreate) -> dict:
    raise NotImplementedError


@router.get("/replenishment/suggestions", response_model=list[ReorderSuggestionOut])
async def list_suggestions() -> list[ReorderSuggestionOut]:
    raise NotImplementedError


@router.post("/replenishment/suggestions/{suggestion_id}/approve", status_code=status.HTTP_202_ACCEPTED)
async def approve_suggestion(suggestion_id: str) -> dict:
    raise NotImplementedError


@router.post("/pick-waves", status_code=status.HTTP_201_CREATED)
async def create_pick_wave(payload: dict) -> dict:
    raise NotImplementedError


@router.post("/pick-waves/{wave_id}/release", status_code=status.HTTP_202_ACCEPTED)
async def release_pick_wave(wave_id: str) -> dict:
    raise NotImplementedError


@router.post("/pick-tasks/{task_id}/confirm", status_code=status.HTTP_202_ACCEPTED)
async def confirm_pick_task(task_id: str, payload: dict) -> dict:
    raise NotImplementedError


@router.post("/shipments", status_code=status.HTTP_201_CREATED)
async def create_shipment(payload: dict) -> dict:
    raise NotImplementedError


@router.post("/shipments/{shipment_id}/dispatch", status_code=status.HTTP_202_ACCEPTED)
async def dispatch_shipment(shipment_id: str) -> dict:
    raise NotImplementedError
