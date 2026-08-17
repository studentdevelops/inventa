"""FastAPI router for POS."""

from fastapi import APIRouter, status

from .schemas import (
    CloseSessionCommand,
    ConflictResolutionCommand,
    OpenSessionCommand,
    PosRegisterCreate,
    PosRegisterOut,
    PosSessionOut,
    PosSnapshotResponse,
    SyncEnvelope,
    SyncResponse,
)


router = APIRouter(prefix="/v1", tags=["pos"])


@router.get("/pos/registers", response_model=list[PosRegisterOut])
async def list_registers() -> list[PosRegisterOut]:
    raise NotImplementedError


@router.post("/pos/registers", response_model=PosRegisterOut, status_code=status.HTTP_201_CREATED)
async def create_register(payload: PosRegisterCreate) -> PosRegisterOut:
    raise NotImplementedError


@router.post("/pos/sessions", response_model=PosSessionOut, status_code=status.HTTP_201_CREATED)
async def open_session(payload: OpenSessionCommand) -> PosSessionOut:
    raise NotImplementedError


@router.get("/pos/sessions/{session_id}", response_model=PosSessionOut)
async def get_session(session_id: str) -> PosSessionOut:
    raise NotImplementedError


@router.post(
    "/pos/sessions/{session_id}/transactions",
    response_model=dict,
    status_code=status.HTTP_201_CREATED,
)
async def post_transaction(session_id: str, payload: dict) -> dict:
    raise NotImplementedError


@router.post("/pos/sessions/{session_id}/sync", response_model=SyncResponse)
async def sync_transactions(session_id: str, payload: SyncEnvelope) -> SyncResponse:
    raise NotImplementedError


@router.post(
    "/pos/sessions/{session_id}/close",
    response_model=PosSessionOut,
    status_code=status.HTTP_202_ACCEPTED,
)
async def close_session(session_id: str, payload: CloseSessionCommand) -> PosSessionOut:
    raise NotImplementedError


@router.get("/pos/snapshot", response_model=PosSnapshotResponse)
async def get_snapshot() -> PosSnapshotResponse:
    raise NotImplementedError


@router.get("/pos/conflicts", response_model=list[dict])
async def list_conflicts() -> list[dict]:
    raise NotImplementedError


@router.post("/pos/conflicts/{conflict_id}/resolve", status_code=status.HTTP_202_ACCEPTED)
async def resolve_conflict(
    conflict_id: str, payload: ConflictResolutionCommand
) -> dict:
    raise NotImplementedError
