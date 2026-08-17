"""FastAPI router for organization.

ARCHITECTURE NOTE: Routes are thin. They validate input, resolve the
authenticated `Principal`, delegate to a service, and return the DTO.
No business logic lives here.
"""

from typing import Annotated

from fastapi import APIRouter, Depends, status

from ..shared.auth import get_principal, require_permission, require_tenant_match
from ..shared.db import tenant_session
from ..shared.errors import DomainError
from ..shared.principal import Principal
from .repositories import BinRepositoryImpl, LocationRepositoryImpl
from .schemas import (
    BinCreate,
    BinOut,
    LocationCreate,
    LocationOut,
    LocationUpdate,
    TenantCreate,
    TenantDomainOut,
    TenantOut,
)
from .services import LocationService, TenantService

router = APIRouter(prefix="/v1", tags=["organization"])

_tenants = TenantService()
_locations = LocationService()


@router.post("/tenants", response_model=TenantOut, status_code=status.HTTP_201_CREATED)
async def create_tenant(
    payload: TenantCreate,
    principal: Annotated[Principal, Depends(get_principal)],
) -> TenantOut:
    require_permission(principal, "tenants.create")
    tenant_id = await _tenants.create_tenant(payload, principal.user_id)
    return await _tenant_out(tenant_id)


@router.get("/tenants/{tenant_id}", response_model=TenantOut)
async def get_tenant(
    tenant_id: str,
    principal: Annotated[Principal, Depends(get_principal)],
) -> TenantOut:
    require_tenant_match(principal, tenant_id)
    return await _tenant_out(tenant_id)


@router.get("/tenants/{tenant_id}/domains", response_model=list[TenantDomainOut])
async def get_tenant_domains(
    tenant_id: str,
    principal: Annotated[Principal, Depends(get_principal)],
) -> list[TenantDomainOut]:
    require_tenant_match(principal, tenant_id)
    domains = await _tenants.list_domains(tenant_id)
    return [TenantDomainOut.model_validate(d) for d in domains]


@router.post("/tenants/{tenant_id}/locations", response_model=LocationOut, status_code=status.HTTP_201_CREATED)
async def create_location(
    tenant_id: str,
    payload: LocationCreate,
    principal: Annotated[Principal, Depends(get_principal)],
) -> LocationOut:
    require_tenant_match(principal, tenant_id)
    require_permission(principal, "organization.locations.create")
    location_id = await _locations.create_location(tenant_id, payload)
    return await _location_out(location_id, tenant_id)


@router.get("/tenants/{tenant_id}/locations", response_model=list[LocationOut])
async def list_locations(
    tenant_id: str,
    principal: Annotated[Principal, Depends(get_principal)],
) -> list[LocationOut]:
    require_tenant_match(principal, tenant_id)
    locations = await _locations.list_locations(tenant_id)
    return [LocationOut.model_validate(loc) for loc in locations]


@router.get("/locations/{location_id}", response_model=LocationOut)
async def get_location(
    location_id: str,
    principal: Annotated[Principal, Depends(get_principal)],
) -> LocationOut:
    with tenant_session(principal.tenant_id) as session:
        location = LocationRepositoryImpl().get(location_id)
        if location is None:
            raise DomainError("Location does not exist", code="LOCATION_NOT_FOUND", http_status=404)
        require_tenant_match(principal, str(location.tenant_id))
        return LocationOut.model_validate(location)


@router.patch("/locations/{location_id}", response_model=LocationOut)
async def update_location(
    location_id: str,
    payload: LocationUpdate,
    principal: Annotated[Principal, Depends(get_principal)],
) -> LocationOut:
    with tenant_session(principal.tenant_id) as session:
        location = LocationRepositoryImpl().get(location_id)
        if location is None:
            raise DomainError("Location does not exist", code="LOCATION_NOT_FOUND", http_status=404)
        require_tenant_match(principal, str(location.tenant_id))
    require_permission(principal, "organization.locations.update")
    await _locations.update_location(location_id, payload)
    return await _location_out(location_id, principal.tenant_id)


@router.post("/locations/{location_id}/bins", response_model=BinOut, status_code=status.HTTP_201_CREATED)
async def create_bin(
    location_id: str,
    payload: BinCreate,
    principal: Annotated[Principal, Depends(get_principal)],
) -> BinOut:
    with tenant_session(principal.tenant_id) as session:
        location = LocationRepositoryImpl().get(location_id)
        if location is None:
            raise DomainError("Location does not exist", code="LOCATION_NOT_FOUND", http_status=404)
        require_tenant_match(principal, str(location.tenant_id))
    bin_id = await _locations.create_bin(location_id, payload)
    with tenant_session(principal.tenant_id) as session:
        bin_row = BinRepositoryImpl().get(bin_id)
        if bin_row is None:  # pragma: no cover
            raise RuntimeError("bin not found after creation")
        return BinOut.model_validate(bin_row)


async def _tenant_out(tenant_id: str) -> TenantOut:
    data = await _tenants.get_tenant(tenant_id)
    return TenantOut.model_validate(data)


async def _location_out(location_id: str, tenant_id: str) -> LocationOut:
    with tenant_session(tenant_id) as session:
        location = LocationRepositoryImpl().get(location_id)
        if location is None:  # pragma: no cover
            raise RuntimeError("location not found")
        return LocationOut.model_validate(location)