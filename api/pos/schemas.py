"""Pydantic schemas for POS."""

from datetime import datetime
from decimal import Decimal
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class PosRegisterCreate(BaseModel):
    location_id: str
    code: str
    name: str


class PosRegisterOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    location_id: str
    code: str
    name: str
    status: str


class OpenSessionCommand(BaseModel):
    register_id: str
    opening_cash: Decimal = Decimal("0")


class PosSessionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    register_id: str
    location_id: str
    cashier_user_id: str
    opening_cash: Decimal
    status: str
    opened_at: datetime
    closed_at: datetime | None


class PosTransactionCreate(BaseModel):
    """Local POS transaction envelope (online or offline)."""

    client_transaction_id: str
    client_sequence: int
    operation: str  # SALE_POST | RETURN | TENDER
    payload: dict[str, Any]
    catalog_version: int | None = None
    idempotency_key: str
    sync_status: str = "PENDING"


class SyncEnvelope(BaseModel):
    """A batch of one or more offline transactions."""

    transactions: list[PosTransactionCreate] = Field(min_length=1)


class SyncReceipt(BaseModel):
    client_transaction_id: str
    idempotency_key: str
    status: str  # ACCEPTED | CONFLICT | QUARANTINED
    server_result: dict[str, Any] | None = None
    conflict_code: str | None = None


class SyncResponse(BaseModel):
    receipts: list[SyncReceipt]
    catalog_version: int | None = None


class CloseSessionCommand(BaseModel):
    counted_cash: Decimal
    notes: str | None = None


class ConflictResolutionCommand(BaseModel):
    """Manager decision on a conflicted sync receipt."""

    resolution: str  # ACCEPT | VOID_AT_REGISTER | MANUAL_RECONCILE
    notes: str | None = None


class PosSnapshotResponse(BaseModel):
    """Server snapshot for the offline catalog."""

    catalog_version: int
    items: list[dict[str, Any]]
    inventory: list[dict[str, Any]]
    tax_profiles: list[dict[str, Any]]
    generated_at: datetime
