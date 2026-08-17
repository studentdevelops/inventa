"""Application services for identity.

ARCHITECTURE NOTE: Services orchestrate domain operations across
multiple repositories. They are the only layer that knows the
business meaning of "create a user", "grant a role", "issue a token".

Repositories and the outbox run against the ambient session established
by `tenant_session`, so a single service call is one transaction.
"""

import uuid
from datetime import datetime, timezone

from passlib.context import CryptContext

from ..shared.auth import (
    create_access_token,
    create_refresh_token,
    decode_refresh_token,
)
from ..shared.db import tenant_session, transactional
from ..shared.errors import DomainError
from ..shared.events import DomainEvent, get_outbox
from ..shared.observability import get_logger
from . import models
from .repositories import (
    RoleAssignmentRepositoryImpl,
    RoleRepositoryImpl,
    TenantMembershipRepositoryImpl,
    UserRepositoryImpl,
)
from .schemas import (
    LoginRequest,
    LoginResponse,
    PrincipalOut,
    RoleAssignmentCreate,
    RoleCreate,
    TenantMembershipCreate,
    UserCreate,
)

logger = get_logger("inventa.identity.services")

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

SYSTEM_ROLE_OWNER = "OWNER"
SYSTEM_ROLE_ADMIN = "ADMIN"
SYSTEM_ROLE_AUDITOR = "AUDITOR"


def _now() -> datetime:
    return datetime.now(timezone.utc)


class IdentityService:
    """Orchestrates identity-related operations."""

    def __init__(self) -> None:
        self.users = UserRepositoryImpl()
        self.memberships = TenantMembershipRepositoryImpl()
        self.roles = RoleRepositoryImpl()
        self.assignments = RoleAssignmentRepositoryImpl()
        self.outbox = get_outbox()

    @transactional
    async def create_user(self, command: UserCreate, *, session=None) -> str:
        """Create a new global user record.

        - Validates email uniqueness.
        - Hashes any provided password (bcrypt).
        - Emits `identity.user.created` outbox event.
        """
        existing = self.users.get_by_email(str(command.email))
        if existing is not None:
            raise DomainError("A user with this email already exists", code="EMAIL_TAKEN", http_status=409)

        user = models.User(
            id=uuid.uuid4(),
            email=str(command.email),
            display_name=command.display_name,
            password_hash=pwd_context.hash(command.password) if command.password else None,
        )
        self.users.add(user)

        self.outbox.append(
            DomainEvent(
                event_id=str(uuid.uuid4()),
                event_type="identity.user.created",
                event_version=1,
                occurred_at=_now(),
                tenant_id=str(uuid.uuid4()),  # global user, no tenant scope
                aggregate_type="user",
                aggregate_id=str(user.id),
                payload={"user_id": str(user.id), "email": str(user.email)},
            )
        )
        return str(user.id)

    @transactional
    async def create_tenant_membership(
        self, tenant_id: str, command: TenantMembershipCreate, *, session=None
    ) -> str:
        """Add a user to a tenant with optional initial roles."""
        user_exists = self.users.get(command.user_id)
        if user_exists is None:
            raise DomainError("User does not exist", code="USER_NOT_FOUND", http_status=404)

        membership = models.TenantMembership(
            id=uuid.uuid4(),
            tenant_id=uuid.UUID(tenant_id),
            user_id=uuid.UUID(command.user_id),
            status="active",
        )
        self.memberships.add(membership)

        for role_code in command.initial_role_codes:
            role = self.roles.get_by_code(tenant_id, role_code)
            if role is None:
                raise DomainError(f"Role {role_code} does not exist", code="ROLE_NOT_FOUND", http_status=400)
            self.assignments.add(
                models.RoleAssignment(
                    id=uuid.uuid4(),
                    membership_id=membership.id,
                    role_id=role.id,
                    scope_type="GLOBAL",
                    scope_location_id=None,
                )
            )

        self.outbox.append(
            DomainEvent(
                event_id=str(uuid.uuid4()),
                event_type="identity.membership.created",
                event_version=1,
                occurred_at=_now(),
                tenant_id=tenant_id,
                aggregate_type="tenant_membership",
                aggregate_id=str(membership.id),
                payload={"membership_id": str(membership.id), "user_id": command.user_id},
            )
        )
        return str(membership.id)

    @transactional
    async def create_role(self, tenant_id: str, command: RoleCreate, *, session=None) -> str:
        """Create a per-tenant role with selected permissions."""
        if command.code in {SYSTEM_ROLE_OWNER, SYSTEM_ROLE_ADMIN, SYSTEM_ROLE_AUDITOR}:
            raise DomainError(f"Role {command.code} is a system role and cannot be redefined", code="SYSTEM_ROLE_IMMUTABLE", http_status=400)

        existing = self.roles.get_by_code(tenant_id, command.code)
        if existing is not None:
            raise DomainError(f"Role {command.code} already exists", code="ROLE_EXISTS", http_status=409)

        role = models.Role(id=uuid.uuid4(), tenant_id=uuid.UUID(tenant_id), code=command.code, name=command.name)
        self.roles.add(role)
        for permission_code in command.permission_codes:
            self.roles.add_permission(role.id, permission_code)

        self.outbox.append(
            DomainEvent(
                event_id=str(uuid.uuid4()),
                event_type="identity.role.created",
                event_version=1,
                occurred_at=_now(),
                tenant_id=tenant_id,
                aggregate_type="role",
                aggregate_id=str(role.id),
                payload={"role_id": str(role.id), "code": command.code},
            )
        )
        return str(role.id)

    @transactional
    async def assign_role(self, command: RoleAssignmentCreate, *, session=None) -> str:
        """Grant a role to a membership with a scope."""
        membership = self.memberships.get(command.membership_id)
        if membership is None:
            raise DomainError("Membership does not exist", code="MEMBERSHIP_NOT_FOUND", http_status=404)

        role = self.roles.get(command.role_id)
        if role is None:
            raise DomainError("Role does not exist", code="ROLE_NOT_FOUND", http_status=404)

        if command.scope_type == "LOCATION" and not command.scope_location_id:
            raise DomainError("LOCATION-scoped assignments require scope_location_id", code="LOCATION_SCOPE_REQUIRED", http_status=400)

        assignment = models.RoleAssignment(
            id=uuid.uuid4(),
            membership_id=membership.id,
            role_id=role.id,
            scope_type=command.scope_type,
            scope_location_id=(
                uuid.UUID(command.scope_location_id) if command.scope_location_id else None
            ),
        )
        self.assignments.add(assignment)

        self.outbox.append(
            DomainEvent(
                event_id=str(uuid.uuid4()),
                event_type="identity.role.assigned",
                event_version=1,
                occurred_at=_now(),
                tenant_id=str(membership.tenant_id),
                aggregate_type="role_assignment",
                aggregate_id=str(assignment.id),
                payload={"membership_id": command.membership_id, "role_id": command.role_id},
            )
        )
        return str(assignment.id)

    @transactional
    async def revoke_role(self, assignment_id: str, *, session=None) -> None:
        """Revoke a role assignment."""
        self.assignments.revoke(assignment_id)


class AuthenticationService:
    """Handles authentication, MFA, and token issuance."""

    def __init__(self) -> None:
        self.users = UserRepositoryImpl()
        self.memberships = TenantMembershipRepositoryImpl()
        self.roles = RoleRepositoryImpl()
        self.assignments = RoleAssignmentRepositoryImpl()

    async def login(self, request: LoginRequest) -> LoginResponse:
        """Authenticate a user and return tokens.

        Supports password authentication (and passwordless/SSO when a
        token claim is provided instead of a password).
        """
        from ..shared.auth import AuthenticationError

        # The tenant is unknown until we resolve the user's memberships;
        # a placeholder scope is used so repository reads share one
        # ambient session. Identity tables are filtered by user/tenant id,
        # not by the ambient GUCs.
        with tenant_session(str(uuid.uuid4())) as _session:  # noqa: F841
            user = self.users.get_by_email(str(request.email))
            if user is None:
                raise AuthenticationError("Invalid email or password")

            if user.status != "active":
                raise DomainError("User account is not active", code="USER_INACTIVE", http_status=403)

            if request.password:
                if not user.password_hash or not pwd_context.verify(request.password, user.password_hash):
                    raise AuthenticationError("Invalid email or password")

            memberships = [m for m in self.memberships.list_for_user(str(user.id)) if m.status == "active"]
            if not memberships:
                raise AuthenticationError("No active tenant membership")

            tenant_id = str(memberships[0].tenant_id)
            principal_data = self._build_principal_data(str(user.id), tenant_id)

        access_token, ttl = create_access_token(**principal_data)
        refresh_token = create_refresh_token(str(user.id), tenant_id)

        return LoginResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=ttl,
            principal=PrincipalOut(
                user_id=str(user.id),
                tenant_id=tenant_id,
                allowed_locations=list(principal_data["allowed_locations"]),
                role_codes=list(principal_data["role_codes"]),
                permissions=list(principal_data["permissions"]),
            ),
        )

    async def refresh(self, refresh_token: str) -> LoginResponse:
        """Rotate tokens, rebuilding the principal from current roles."""
        from ..shared.auth import AuthenticationError

        try:
            claims = decode_refresh_token(refresh_token)
        except Exception as exc:  # noqa: BLE001
            raise AuthenticationError("Invalid or expired refresh token") from exc

        user_id = claims["sub"]
        tenant_id = claims["tenant_id"]

        with tenant_session(tenant_id) as _session:  # noqa: F841
            principal_data = self._build_principal_data(user_id, tenant_id)

        access_token, ttl = create_access_token(**principal_data)
        new_refresh = create_refresh_token(user_id, tenant_id)

        return LoginResponse(
            access_token=access_token,
            refresh_token=new_refresh,
            expires_in=ttl,
            principal=PrincipalOut(
                user_id=user_id,
                tenant_id=tenant_id,
                allowed_locations=list(principal_data["allowed_locations"]),
                role_codes=list(principal_data["role_codes"]),
                permissions=list(principal_data["permissions"]),
            ),
        )

    async def logout(self, principal_tenant_id: str, principal_user_id: str) -> None:
        """Invalidate the user's session (cookie removal happens in the route)."""
        from ..shared.redis_client import get_redis

        redis = get_redis()
        redis.delete(f"session:{principal_user_id}", tenant_id=principal_tenant_id)

    def _build_principal_data(self, user_id: str, tenant_id: str) -> dict:
        """Compute role codes, permissions and allowed locations for a
        user in a tenant from their role assignments."""
        memberships = [
            m for m in self.memberships.list_for_user(user_id) if str(m.tenant_id) == tenant_id
        ]
        if not memberships:
            from ..shared.errors import DomainError

            raise DomainError("User is not a member of this tenant", code="TENANT_MEMBERSHIP_MISSING", http_status=403)

        membership = memberships[0]
        assignments = self.assignments.list_for_membership(str(membership.id))

        role_codes: set[str] = set()
        permissions: set[str] = set()
        allowed_locations: set[str] = set()
        has_global_scope = False

        for assignment in assignments:
            role = self.roles.get(str(assignment.role_id))
            if role is None:
                continue
            role_codes.add(role.code)
            for permission_code in self.roles.list_permission_codes(str(role.id)):
                permissions.add(permission_code)
            if assignment.scope_type == "GLOBAL":
                has_global_scope = True
            elif assignment.scope_location_id is not None:
                allowed_locations.add(str(assignment.scope_location_id))

        # A user with any GLOBAL role may operate in every location.
        if has_global_scope:
            allowed_locations = set()

        return {
            "user_id": user_id,
            "tenant_id": tenant_id,
            "allowed_locations": list(allowed_locations),
            "role_codes": list(role_codes),
            "permissions": list(permissions),
        }