"""Repository interfaces and implementations for organization.

Concrete adapters operate against the ambient session established by
`tenant_session` so a service call is a single transaction.
"""

import uuid
from collections.abc import Iterable
from typing import Protocol

from sqlalchemy import func, select

from ..shared.db import current_session
from . import models


class TenantRepository(Protocol):
    def get(self, tenant_id: str) -> models.Tenant | None: ...
    def add(self, tenant: models.Tenant) -> None: ...
    def list_for_user(self, user_id: str) -> Iterable[models.Tenant]: ...


class TenantDomainRepository(Protocol):
    def list_for_tenant(self, tenant_id: str) -> Iterable[models.TenantDomain]: ...
    def enable(self, tenant_id: str, domain_id: int) -> None: ...
    def disable(self, tenant_id: str, domain_id: int) -> None: ...


class LocationRepository(Protocol):
    def get(self, location_id: str) -> models.Location | None: ...
    def list_for_tenant(self, tenant_id: str) -> Iterable[models.Location]: ...
    def add(self, location: models.Location) -> None: ...
    def update(self, location_id: str, **fields: object) -> None: ...
    def count_for_tenant(self, tenant_id: str) -> int: ...


class BinRepository(Protocol):
    def get(self, bin_id: str) -> models.Bin | None: ...
    def list_for_location(self, location_id: str) -> Iterable[models.Bin]: ...
    def add(self, bin: models.Bin) -> None: ...


def _session():
    return current_session()


def _uid(value: str) -> uuid.UUID:
    return uuid.UUID(value)


class TenantRepositoryImpl:
    def get(self, tenant_id: str) -> models.Tenant | None:
        return _session().get(models.Tenant, _uid(tenant_id))

    def add(self, tenant: models.Tenant) -> None:
        _session().add(tenant)

    def list_for_user(self, user_id: str) -> Iterable[models.Tenant]:
        # Join via tenant_memberships (identity table).
        from ..identity.models import TenantMembership

        stmt = (
            select(models.Tenant)
            .join(TenantMembership, TenantMembership.tenant_id == models.Tenant.id)
            .where(TenantMembership.user_id == _uid(user_id))
        )
        return list(_session().execute(stmt).scalars())


class TenantDomainRepositoryImpl:
    def list_for_tenant(self, tenant_id: str) -> Iterable[models.TenantDomain]:
        return list(
            _session()
            .execute(
                select(models.TenantDomain).where(
                    models.TenantDomain.tenant_id == _uid(tenant_id)
                )
            )
            .scalars()
        )

    def enable(self, tenant_id: str, domain_id: int) -> None:
        _session().add(
            models.TenantDomain(tenant_id=_uid(tenant_id), domain_id=domain_id)
        )

    def disable(self, tenant_id: str, domain_id: int) -> None:
        row = _session().get(models.TenantDomain, (_uid(tenant_id), domain_id))
        if row is not None:
            _session().delete(row)


class LocationRepositoryImpl:
    def get(self, location_id: str) -> models.Location | None:
        return _session().get(models.Location, _uid(location_id))

    def list_for_tenant(self, tenant_id: str) -> Iterable[models.Location]:
        return list(
            _session()
            .execute(
                select(models.Location)
                .where(models.Location.tenant_id == _uid(tenant_id))
                .order_by(models.Location.created_at)
            )
            .scalars()
        )

    def add(self, location: models.Location) -> None:
        _session().add(location)

    def update(self, location_id: str, **fields: object) -> None:
        location = _session().get(models.Location, _uid(location_id))
        if location is None:
            return
        for key, value in fields.items():
            setattr(location, key, value)

    def count_for_tenant(self, tenant_id: str) -> int:
        return _session().execute(
            select(func.count()).select_from(models.Location).where(
                models.Location.tenant_id == _uid(tenant_id)
            )
        ).scalar_one()


class BinRepositoryImpl:
    def get(self, bin_id: str) -> models.Bin | None:
        return _session().get(models.Bin, _uid(bin_id))

    def list_for_location(self, location_id: str) -> Iterable[models.Bin]:
        return list(
            _session()
            .execute(
                select(models.Bin).where(models.Bin.location_id == _uid(location_id))
            )
            .scalars()
        )

    def add(self, bin: models.Bin) -> None:
        _session().add(bin)