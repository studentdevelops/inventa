"""Application services for organization.

ARCHITECTURE NOTE: Tenant is the root of the tenancy hierarchy. A
retail shop, wholesale warehouse, or production plant is a `Location`
inside the tenant, NOT a separate tenant. Services run inside a single
transaction (ambient session) and emit outbox events for every
material mutation.
"""

import uuid
from datetime import datetime, timezone

from sqlalchemy import select

from ..shared.db import tenant_session, transactional
from ..shared.errors import DomainError
from ..shared.events import DomainEvent, get_outbox
from ..shared.observability import get_logger
from . import models
from .repositories import (
    BinRepositoryImpl,
    LocationRepositoryImpl,
    TenantDomainRepositoryImpl,
    TenantRepositoryImpl,
)
from .schemas import BinCreate, LocationCreate, LocationUpdate, TenantCreate

logger = get_logger("inventa.organization.services")

VALID_DOMAINS = {"retail", "wholesale", "producer"}
VALID_LOCATION_TYPES = {"store", "warehouse", "plant", "hub", "virtual"}


def _now() -> datetime:
    return datetime.now(timezone.utc)


class TenantService:
    """Tenant lifecycle and domain enablement."""

    def __init__(self) -> None:
        self.tenants = TenantRepositoryImpl()
        self.domains = TenantDomainRepositoryImpl()
        self.outbox = get_outbox()

    @transactional
    async def create_tenant(self, command: TenantCreate, owner_user_id: str, *, session=None) -> str:
        """Create a tenant and grant the owner membership.

        - Validates domain codes.
        - Persists tenant + tenant_domains atomically.
        - Creates the owner membership with the OWNER role.
        - Emits `tenant.created` outbox event.
        """
        invalid = set(command.domain_codes) - VALID_DOMAINS
        if invalid:
            raise DomainError(f"Unknown domain code(s): {', '.join(sorted(invalid))}", code="INVALID_DOMAIN", http_status=400)

        tenant = models.Tenant(
            id=uuid.uuid4(),
            legal_name=command.legal_name,
            display_name=command.display_name,
            default_currency=command.default_currency,
            timezone=command.timezone,
            status="trial",
        )
        self.tenants.add(tenant)

        for code in command.domain_codes:
            domain = session.execute(
                select(models.Domain).where(models.Domain.code == code)
            ).scalar_one_or_none()
            if domain is None:
                raise DomainError(f"Domain {code} is not seeded", code="INVALID_DOMAIN", http_status=500)
            self.domains.enable(str(tenant.id), domain.id)

        # Owner membership + OWNER role.
        from ..identity.models import Role, RoleAssignment, TenantMembership

        owner_role = session.execute(
            select(Role).where(Role.code == "OWNER", Role.tenant_id.is_(None))
        ).scalar_one_or_none()
        if owner_role is None:
            raise DomainError("OWNER system role is not seeded", code="SYSTEM_ROLE_MISSING", http_status=500)

        membership = TenantMembership(
            id=uuid.uuid4(),
            tenant_id=tenant.id,
            user_id=uuid.UUID(owner_user_id),
            status="active",
        )
        session.add(membership)
        session.add(
            RoleAssignment(
                id=uuid.uuid4(),
                membership_id=membership.id,
                role_id=owner_role.id,
                scope_type="GLOBAL",
                scope_location_id=None,
            )
        )

        self.outbox.append(
            DomainEvent(
                event_id=str(uuid.uuid4()),
                event_type="tenant.created",
                event_version=1,
                occurred_at=_now(),
                tenant_id=str(tenant.id),
                aggregate_type="tenant",
                aggregate_id=str(tenant.id),
                payload={
                    "tenant_id": str(tenant.id),
                    "legal_name": command.legal_name,
                    "domain_codes": command.domain_codes,
                },
            )
        )
        return str(tenant.id)

    @transactional
    async def get_tenant(self, tenant_id: str, *, session=None) -> dict[str, object]:
        tenant = self.tenants.get(tenant_id)
        if tenant is None:
            raise DomainError("Tenant does not exist", code="TENANT_NOT_FOUND", http_status=404)
        return {
            "id": str(tenant.id),
            "legal_name": tenant.legal_name,
            "display_name": tenant.display_name,
            "default_currency": tenant.default_currency,
            "timezone": tenant.timezone,
            "status": tenant.status,
            "created_at": tenant.created_at,
        }

    @transactional
    async def list_domains(self, tenant_id: str, *, session=None) -> list[dict[str, object]]:
        rows = self.domains.list_for_tenant(tenant_id)
        result: list[dict[str, object]] = []
        for row in rows:
            domain = session.get(models.Domain, row.domain_id)
            if domain is not None:
                result.append({"domain_id": domain.id, "code": domain.code})
        return result

    @transactional
    async def enable_domain(self, tenant_id: str, domain_code: str, *, session=None) -> None:
        if domain_code not in VALID_DOMAINS:
            raise DomainError(f"Unknown domain code: {domain_code}", code="INVALID_DOMAIN", http_status=400)
        domain = session.execute(
            select(models.Domain).where(models.Domain.code == domain_code)
        ).scalar_one_or_none()
        if domain is None:
            raise DomainError(f"Domain {domain_code} is not seeded", code="INVALID_DOMAIN", http_status=500)
        self.domains.enable(tenant_id, domain.id)
        self.outbox.append(
            DomainEvent(
                event_id=str(uuid.uuid4()),
                event_type="tenant.domain.enabled",
                event_version=1,
                occurred_at=_now(),
                tenant_id=tenant_id,
                aggregate_type="tenant",
                aggregate_id=tenant_id,
                payload={"tenant_id": tenant_id, "domain_code": domain_code},
            )
        )


class LocationService:
    """Location hierarchy and entitlement gating."""

    def __init__(self) -> None:
        self.locations = LocationRepositoryImpl()
        self.bins = BinRepositoryImpl()
        self.outbox = get_outbox()

    @transactional
    async def create_location(self, tenant_id: str, command: LocationCreate, *, session=None) -> str:
        """Create a new location.

        - Enforces `inventory.locations.max` entitlement (trial default).
        - Emits `location.created` outbox event.
        """
        if command.type not in VALID_LOCATION_TYPES:
            raise DomainError(f"type must be one of {', '.join(sorted(VALID_LOCATION_TYPES))}", code="INVALID_LOCATION_TYPE", http_status=400)

        # Trial tenants default to a small location quota. When the
        # billing/entitlement engine is wired, this reads the
        # entitlement snapshot instead.
        location_max = 5
        if self.locations.count_for_tenant(tenant_id) >= location_max:
            from ..shared.errors import EntitlementExceededError

            raise EntitlementExceededError(
                message=f"Location limit of {location_max} reached",
                details={"limit": location_max, "entitlement_key": "inventory.locations.max"},
            )

        domain_id = None
        if command.domain_code:
            domain = session.execute(
                select(models.Domain).where(models.Domain.code == command.domain_code)
            ).scalar_one_or_none()
            domain_id = domain.id if domain is not None else None

        location = models.Location(
            id=uuid.uuid4(),
            tenant_id=uuid.UUID(tenant_id),
            domain_id=domain_id,
            code=command.code,
            name=command.name,
            type=command.type,
            status="active",
            timezone=command.timezone,
            address_json=command.address,
        )
        self.locations.add(location)

        self.outbox.append(
            DomainEvent(
                event_id=str(uuid.uuid4()),
                event_type="location.created",
                event_version=1,
                occurred_at=_now(),
                tenant_id=tenant_id,
                aggregate_type="location",
                aggregate_id=str(location.id),
                payload={"location_id": str(location.id), "code": command.code},
            )
        )
        return str(location.id)

    @transactional
    async def update_location(self, location_id: str, command: LocationUpdate, *, session=None) -> None:
        fields: dict[str, object] = {}
        if command.name is not None:
            fields["name"] = command.name
        if command.status is not None:
            fields["status"] = command.status
        if command.timezone is not None:
            fields["timezone"] = command.timezone
        if command.address is not None:
            fields["address_json"] = command.address
        self.locations.update(location_id, **fields)

    @transactional
    async def list_locations(self, tenant_id: str, *, session=None) -> list[dict[str, object]]:
        locations = self.locations.list_for_tenant(tenant_id)
        return [
            {
                "id": str(loc.id),
                "tenant_id": str(loc.tenant_id),
                "code": loc.code,
                "name": loc.name,
                "type": loc.type,
                "status": loc.status,
                "timezone": loc.timezone,
                "created_at": loc.created_at,
            }
            for loc in locations
        ]

    @transactional
    async def create_bin(self, location_id: str, command: BinCreate, *, session=None) -> str:
        """Create a sub-location bin.

        - Validates parent location is active.
        - Emits `location.bin.created` outbox event.
        """
        location = self.locations.get(location_id)
        if location is None:
            raise DomainError("Location does not exist", code="LOCATION_NOT_FOUND", http_status=404)
        if location.status != "active":
            raise DomainError("Cannot add bins to an inactive location", code="LOCATION_INACTIVE", http_status=400)

        bin_row = models.Bin(
            id=uuid.uuid4(),
            location_id=uuid.UUID(location_id),
            code=command.code,
            name=command.name,
        )
        self.bins.add(bin_row)

        self.outbox.append(
            DomainEvent(
                event_id=str(uuid.uuid4()),
                event_type="location.bin.created",
                event_version=1,
                occurred_at=_now(),
                tenant_id=str(location.tenant_id),
                aggregate_type="bin",
                aggregate_id=str(bin_row.id),
                payload={"bin_id": str(bin_row.id), "location_id": location_id},
            )
        )
        return str(bin_row.id)