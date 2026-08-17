"""FastAPI router for audit."""

from fastapi import APIRouter

from .schemas import AuditEventOut


router = APIRouter(prefix="/v1/audit", tags=["audit"])


@router.get("/events", response_model=list[AuditEventOut])
async def list_events() -> list[AuditEventOut]:
    raise NotImplementedError


@router.get("/entities/{entity_type}/{entity_id}", response_model=list[AuditEventOut])
async def get_entity_history(entity_type: str, entity_id: str) -> list[AuditEventOut]:
    raise NotImplementedError
