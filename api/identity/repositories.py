"""Repository interfaces and implementations for identity.

ARCHITECTURE NOTE: Repositories are the only layer that may issue
SQL queries. They operate against the ambient session established by
`tenant_session`, so every repository call in a unit of work shares
one transaction (including the outbox row). The Protocol definitions
declare the contract; the `*RepositoryImpl` classes are the concrete
adapters.
"""

import uuid
from collections.abc import Iterable
from typing import Protocol

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..shared.db import current_session
from . import models


class UserRepository(Protocol):
    def get(self, user_id: str) -> models.User | None: ...
    def get_by_email(self, email: str) -> models.User | None: ...
    def add(self, user: models.User) -> None: ...
    def list(self, *, limit: int, offset: int) -> Iterable[models.User]: ...


class TenantMembershipRepository(Protocol):
    def get(self, membership_id: str) -> models.TenantMembership | None: ...
    def list_for_user(self, user_id: str) -> Iterable[models.TenantMembership]: ...
    def list_for_tenant(self, tenant_id: str) -> Iterable[models.TenantMembership]: ...
    def add(self, membership: models.TenantMembership) -> None: ...


class RoleRepository(Protocol):
    def get(self, role_id: str) -> models.Role | None: ...
    def get_by_code(self, tenant_id: str | None, code: str) -> models.Role | None: ...
    def add(self, role: models.Role) -> None: ...
    def list_for_tenant(self, tenant_id: str) -> Iterable[models.Role]: ...
    def list_permission_codes(self, role_id: str) -> Iterable[str]: ...
    def add_permission(self, role_id: str, permission_code: str) -> None: ...


class RoleAssignmentRepository(Protocol):
    def list_for_membership(self, membership_id: str) -> Iterable[models.RoleAssignment]: ...
    def add(self, assignment: models.RoleAssignment) -> None: ...
    def revoke(self, assignment_id: str) -> None: ...


def _session() -> Session:
    return current_session()


def _uid(value: str) -> uuid.UUID:
    return uuid.UUID(value)


class UserRepositoryImpl:
    def get(self, user_id: str) -> models.User | None:
        return _session().get(models.User, _uid(user_id))

    def get_by_email(self, email: str) -> models.User | None:
        return _session().execute(
            select(models.User).where(models.User.email == email.lower())
        ).scalar_one_or_none()

    def add(self, user: models.User) -> None:
        _session().add(user)

    def list(self, *, limit: int, offset: int) -> Iterable[models.User]:
        return list(_session().execute(select(models.User).limit(limit).offset(offset)).scalars())


class TenantMembershipRepositoryImpl:
    def get(self, membership_id: str) -> models.TenantMembership | None:
        return _session().get(models.TenantMembership, _uid(membership_id))

    def list_for_user(self, user_id: str) -> Iterable[models.TenantMembership]:
        return list(
            _session()
            .execute(
                select(models.TenantMembership).where(
                    models.TenantMembership.user_id == _uid(user_id)
                )
            )
            .scalars()
        )

    def list_for_tenant(self, tenant_id: str) -> Iterable[models.TenantMembership]:
        return list(
            _session()
            .execute(
                select(models.TenantMembership).where(
                    models.TenantMembership.tenant_id == _uid(tenant_id)
                )
            )
            .scalars()
        )

    def add(self, membership: models.TenantMembership) -> None:
        _session().add(membership)


class RoleRepositoryImpl:
    def get(self, role_id: str) -> models.Role | None:
        return _session().get(models.Role, _uid(role_id))

    def get_by_code(self, tenant_id: str | None, code: str) -> models.Role | None:
        stmt = select(models.Role).where(models.Role.code == code)
        if tenant_id is None:
            stmt = stmt.where(models.Role.tenant_id.is_(None))
        else:
            stmt = stmt.where(models.Role.tenant_id == _uid(tenant_id))
        return _session().execute(stmt).scalar_one_or_none()

    def add(self, role: models.Role) -> None:
        _session().add(role)

    def list_for_tenant(self, tenant_id: str) -> Iterable[models.Role]:
        stmt = select(models.Role).where(
            (models.Role.tenant_id == _uid(tenant_id)) | (models.Role.tenant_id.is_(None))
        )
        return list(_session().execute(stmt).scalars())

    def list_permission_codes(self, role_id: str) -> Iterable[str]:
        stmt = select(models.RolePermission.permission_code).where(
            models.RolePermission.role_id == _uid(role_id)
        )
        return list(_session().execute(stmt).scalars())

    def add_permission(self, role_id: str, permission_code: str) -> None:
        _session().add(
            models.RolePermission(role_id=_uid(role_id), permission_code=permission_code)
        )


class RoleAssignmentRepositoryImpl:
    def list_for_membership(self, membership_id: str) -> Iterable[models.RoleAssignment]:
        return list(
            _session()
            .execute(
                select(models.RoleAssignment).where(
                    models.RoleAssignment.membership_id == _uid(membership_id)
                )
            )
            .scalars()
        )

    def add(self, assignment: models.RoleAssignment) -> None:
        _session().add(assignment)

    def revoke(self, assignment_id: str) -> None:
        assignment = _session().get(models.RoleAssignment, _uid(assignment_id))
        if assignment is not None:
            _session().delete(assignment)