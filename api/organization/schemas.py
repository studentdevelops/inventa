"""Pydantic schemas for organization."""

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from ..shared.schema_utils import UuidStr


class TenantCreate(BaseModel):
    legal_name: str
    display_name: str
    default_currency: str = Field(min_length=3, max_length=3)
    timezone: str
    domain_codes: list[str] = Field(default_factory=list)


class TenantOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UuidStr
    legal_name: str
    display_name: str
    default_currency: str
    timezone: str
    status: str
    created_at: datetime


class TenantDomainOut(BaseModel):
    domain_id: int
    code: str


class LocationCreate(BaseModel):
    code: str
    name: str
    type: str  # store | warehouse | plant | hub | virtual
    domain_code: str | None = None
    timezone: str | None = None
    address: dict[str, str] | None = None


class LocationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UuidStr
    tenant_id: UuidStr
    code: str
    name: str
    type: str
    status: str
    timezone: str | None
    created_at: datetime


class LocationUpdate(BaseModel):
    name: str | None = None
    status: str | None = None
    timezone: str | None = None
    address: dict[str, str] | None = None


class BinCreate(BaseModel):
    code: str
    name: str | None = None


class BinOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UuidStr
    location_id: UuidStr
    code: str
    name: str | None
