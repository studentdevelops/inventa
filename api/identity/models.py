"""SQLAlchemy ORM models for identity.

ARCHITECTURE NOTE: One model per table. Every model that is tenant-scoped
carries `tenant_id`. All FKs are explicit and named.

TODO(implementation): confirm the choice of `CITEXT` for email,
decide on soft-delete semantics, and define the global-vs-tenant
role resolution rules.
"""

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Column,
    DateTime,
    ForeignKey,
    Index,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import CITEXT, UUID

from ..shared.db import Base


class User(Base):
    """A platform-level user record.

    Tenant membership is governed by `TenantMembership`.
    `password_hash` is null for passwordless / SSO-only users.
    """

    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True)
    email = Column(CITEXT, unique=True, nullable=False)
    display_name = Column(String, nullable=False)
    password_hash = Column(String, nullable=True)
    status = Column(String, nullable=False, default="active")
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())


class TenantMembership(Base):
    """Associates a user with a tenant.

    The `tenant_id` column is a logical FK (the `organizations.tenants`
    table) but is duplicated here as a UUID column to enable
    composite indexes without circular FKs.
    """

    __tablename__ = "tenant_memberships"
    __table_args__ = (
        UniqueConstraint("tenant_id", "user_id", name="uq_tenant_memberships_tenant_user"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True)
    tenant_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    status = Column(String, nullable=False, default="active")
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())


class Role(Base):
    """A per-tenant role definition."""

    __tablename__ = "roles"
    __table_args__ = (
        UniqueConstraint("tenant_id", "code", name="uq_roles_tenant_code"),
    )

    id = Column(UUID(as_uuid=True), primary_key=True)
    tenant_id = Column(UUID(as_uuid=True), nullable=True, index=True)  # null = system role
    code = Column(String, nullable=False)
    name = Column(String, nullable=False)


class Permission(Base):
    """Catalog of all permission codes."""

    __tablename__ = "permissions"

    code = Column(String, primary_key=True)
    description = Column(Text, nullable=False)


class RolePermission(Base):
    """Role -> permission mapping."""

    __tablename__ = "role_permissions"
    __table_args__ = (
        UniqueConstraint("role_id", "permission_code", name="uq_role_permissions"),
    )

    role_id = Column(UUID(as_uuid=True), ForeignKey("roles.id"), primary_key=True)
    permission_code = Column(String, ForeignKey("permissions.code"), primary_key=True)


class RoleAssignment(Base):
    """A membership holding a role scoped to GLOBAL or LOCATION."""

    __tablename__ = "role_assignments"
    __table_args__ = (
        CheckConstraint(
            "(scope_type = 'GLOBAL' AND scope_location_id IS NULL) OR "
            "(scope_type = 'LOCATION' AND scope_location_id IS NOT NULL)",
            name="ck_role_assignments_scope",
        ),
        Index("uq_role_assignment_global", "membership_id", "role_id", unique=True, postgresql_where="scope_type = 'GLOBAL'"),
        Index(
            "uq_role_assignment_location",
            "membership_id", "role_id", "scope_location_id",
            unique=True, postgresql_where="scope_type = 'LOCATION'",
        ),
    )

    id = Column(UUID(as_uuid=True), primary_key=True)
    membership_id = Column(UUID(as_uuid=True), ForeignKey("tenant_memberships.id"), nullable=False)
    role_id = Column(UUID(as_uuid=True), ForeignKey("roles.id"), nullable=False)
    scope_type = Column(String, nullable=False)
    scope_location_id = Column(UUID(as_uuid=True), nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
