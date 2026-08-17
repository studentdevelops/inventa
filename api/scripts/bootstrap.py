"""Development bootstrap.

Creates all tables from the ORM models (`Base.metadata.create_all`),
seeds the system domains/permissions/roles, and provisions a demo
tenant with an owner user so the platform is usable end-to-end.

Usage:
    python -m api.scripts.bootstrap [--email admin@inventa.local] [--password change-me]

This script is for LOCAL DEVELOPMENT ONLY. Production provisioning must
go through Alembic migrations plus the identity/organization services.
"""

import argparse
import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

import sqlalchemy as sa  # noqa: E402
from sqlalchemy import select  # noqa: E402

from api.identity import models as identity_models  # noqa: E402
from api.organization import models as organization_models  # noqa: E402
from api.shared.db import Base, get_engine, get_session_factory, tenant_session  # noqa: E402
from api.shared.seed import PERMISSIONS, SYSTEM_DOMAINS, system_roles  # noqa: E402

# Import every context so all models register on Base.metadata.
from api.catalog import models as _catalog_models  # noqa: E402,F401
from api.inventory import models as _inventory_models  # noqa: E402,F401
from api.procurement import models as _procurement_models  # noqa: E402,F401
from api.sales import models as _sales_models  # noqa: E402,F401
from api.pos import models as _pos_models  # noqa: E402,F401
from api.billing import models as _billing_models  # noqa: E402,F401
from api.compliance import models as _compliance_models  # noqa: E402,F401
from api.files import models as _files_models  # noqa: E402,F401
from api.audit import models as _audit_models  # noqa: E402,F401
from api.shared.events import OutboxEvent  # noqa: E402
from api.shared.idempotency import IdempotencyRecord  # noqa: E402


def seed_system_data() -> None:
    """Idempotently seed domains, permissions, and system roles."""
    from passlib.context import CryptContext

    session_factory = get_session_factory()
    session = session_factory()
    try:
        if session.execute(select(identity_models.Permission).limit(1)).first() is None:
            session.add_all(
                [
                    identity_models.Permission(code=code, description=description)
                    for code, description in PERMISSIONS
                ]
            )

        for domain in SYSTEM_DOMAINS:
            existing = session.get(organization_models.Domain, domain["id"])
            if existing is None:
                session.add(
                    organization_models.Domain(id=domain["id"], code=domain["code"], name=domain["name"])
                )

        for role in system_roles():
            existing = session.execute(
                select(identity_models.Role).where(
                    identity_models.Role.code == role["code"],
                    identity_models.Role.tenant_id.is_(None),
                )
            ).scalar_one_or_none()
            if existing is not None:
                continue
            new_role = identity_models.Role(
                id=role["id"],
                tenant_id=None,
                code=role["code"],
                name=role["name"],
            )
            session.add(new_role)
            for permission_code in role["permissions"]:
                session.add(
                    identity_models.RolePermission(role_id=role["id"], permission_code=permission_code)
                )

        session.commit()
    finally:
        session.close()


def provision_demo_tenant(email: str, password: str) -> str:
    """Create (or return the existing) demo tenant with an OWNER user."""
    from passlib.context import CryptContext

    pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
    session_factory = get_session_factory()
    session = session_factory()
    try:
        user = session.execute(
            select(identity_models.User).where(identity_models.User.email == email.lower())
        ).scalar_one_or_none()

        if user is None:
            user = identity_models.User(
                id=uuid.uuid4(),
                email=email.lower(),
                display_name="Demo Owner",
                password_hash=pwd_context.hash(password),
            )
            session.add(user)
            session.flush()

        tenant = session.execute(
            select(organization_models.Tenant).where(
                organization_models.Tenant.legal_name == "Demo Trading Co."
            )
        ).scalar_one_or_none()

        if tenant is None:
            tenant = organization_models.Tenant(
                id=uuid.uuid4(),
                legal_name="Demo Trading Co.",
                display_name="Demo Trading Co.",
                default_currency="INR",
                timezone="Asia/Kolkata",
                status="trial",
            )
            session.add(tenant)
            session.flush()

            retail_domain = session.get(organization_models.Domain, 1)
            if retail_domain is not None:
                session.add(
                    organization_models.TenantDomain(tenant_id=tenant.id, domain_id=retail_domain.id)
                )

        membership = session.execute(
            select(identity_models.TenantMembership).where(
                identity_models.TenantMembership.tenant_id == tenant.id,
                identity_models.TenantMembership.user_id == user.id,
            )
        ).scalar_one_or_none()

        if membership is None:
            membership = identity_models.TenantMembership(
                id=uuid.uuid4(),
                tenant_id=tenant.id,
                user_id=user.id,
                status="active",
            )
            session.add(membership)
            session.flush()

        owner_role = session.execute(
            select(identity_models.Role).where(
                identity_models.Role.code == "OWNER", identity_models.Role.tenant_id.is_(None)
            )
        ).scalar_one_or_none()
        if owner_role is not None:
            has_assignment = session.execute(
                select(identity_models.RoleAssignment).where(
                    identity_models.RoleAssignment.membership_id == membership.id,
                    identity_models.RoleAssignment.role_id == owner_role.id,
                )
            ).first()
            if has_assignment is None:
                session.add(
                    identity_models.RoleAssignment(
                        id=uuid.uuid4(),
                        membership_id=membership.id,
                        role_id=owner_role.id,
                        scope_type="GLOBAL",
                        scope_location_id=None,
                    )
                )

        location = session.execute(
            select(organization_models.Location).where(
                organization_models.Location.tenant_id == tenant.id,
                organization_models.Location.code == "HQ",
            )
        ).scalar_one_or_none()
        if location is None:
            session.add(
                organization_models.Location(
                    id=uuid.uuid4(),
                    tenant_id=tenant.id,
                    domain_id=1,
                    code="HQ",
                    name="Head Office Store",
                    type="store",
                    status="active",
                    timezone="Asia/Kolkata",
                )
            )

        session.commit()
        return str(tenant.id)
    finally:
        session.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="Inventa development bootstrap")
    parser.add_argument("--email", default="admin@inventa.com")
    parser.add_argument("--password", default="change-me")
    args = parser.parse_args()

    print("Creating tables from ORM models...")
    Base.metadata.create_all(get_engine())

    print("Seeding system data...")
    seed_system_data()

    print("Provisioning demo tenant...")
    tenant_id = provision_demo_tenant(args.email, args.password)

    print(f"Done. Demo tenant: {tenant_id}")
    print(f"Login with {args.email} / {args.password} at http://localhost:3000/login")


if __name__ == "__main__":
    main()