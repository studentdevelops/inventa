"""Pydantic schemas for identity.

ARCHITECTURE NOTE: DTOs are intentionally separate from ORM models.
Models know about persistence; DTOs know about API contracts.
Identifiers serialize as strings via `UuidStr`.
"""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from ..shared.schema_utils import UuidStr


class UserCreate(BaseModel):
    email: EmailStr
    display_name: str = Field(min_length=1, max_length=200)
    password: str | None = Field(default=None, min_length=8, max_length=200)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UuidStr
    email: EmailStr
    display_name: str
    status: str
    created_at: datetime


class TenantMembershipCreate(BaseModel):
    user_id: str
    initial_role_codes: list[str] = Field(default_factory=list)


class TenantMembershipOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UuidStr
    tenant_id: UuidStr
    user_id: UuidStr
    status: str


class RoleCreate(BaseModel):
    code: str
    name: str
    permission_codes: list[str] = Field(default_factory=list)


class RoleOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UuidStr
    tenant_id: UuidStr | None
    code: str
    name: str
    permissions: list[str] = Field(default_factory=list)


class RoleAssignmentCreate(BaseModel):
    membership_id: str
    role_id: str
    scope_type: str  # GLOBAL | LOCATION
    scope_location_id: str | None = None


class LoginRequest(BaseModel):
    email: EmailStr
    password: str | None = None
    token: str | None = None  # for passwordless / SSO callbacks


class LoginResponse(BaseModel):
    access_token: str
    refresh_token: str
    expires_in: int
    principal: "PrincipalOut"


class PrincipalOut(BaseModel):
    user_id: str
    tenant_id: str
    allowed_locations: list[str]
    role_codes: list[str]
    permissions: list[str]


PrincipalOut.model_rebuild()
LoginResponse.model_rebuild()
