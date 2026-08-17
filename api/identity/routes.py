"""FastAPI router for identity.

ARCHITECTURE NOTE: Routes are thin. They validate input, build the
`Principal`, delegate to a service, and return the DTO. No business
logic lives here.

`/me` returns the principal claims (matching the frontend contract in
`lib/api-client`); it is authenticated through the bearer token or the
HttpOnly session cookie set at login.
"""

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Response, status

from ..shared.auth import (
    build_session_cookie,
    get_principal,
    require_permission,
    SESSION_COOKIE,
)
from ..shared.db import tenant_session
from ..shared.principal import Principal
from .repositories import (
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
    RoleOut,
    TenantMembershipCreate,
    TenantMembershipOut,
    UserCreate,
    UserOut,
)
from .services import AuthenticationService, IdentityService

router = APIRouter(prefix="/v1", tags=["identity"])

# Singleton service instances. Collaborators are stateless.
_identity = IdentityService()
_auth = AuthenticationService()


@router.post("/auth/login", response_model=LoginResponse)
async def login(response: Response, payload: LoginRequest) -> LoginResponse:
    result = await _auth.login(payload)
    cookie = build_session_cookie(result.access_token, result.expires_in)
    response.set_cookie(**cookie)
    return result


@router.post("/auth/refresh", response_model=LoginResponse)
async def refresh_token(response: Response, refresh_token: str) -> LoginResponse:
    result = await _auth.refresh(refresh_token)
    cookie = build_session_cookie(result.access_token, result.expires_in)
    response.set_cookie(**cookie)
    return result


@router.post("/auth/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(response: Response, principal: Annotated[Principal, Depends(get_principal)]) -> None:
    await _auth.logout(principal.tenant_id, principal.user_id)
    response.delete_cookie(SESSION_COOKIE, path="/")


@router.get("/me", response_model=PrincipalOut)
async def get_me(principal: Annotated[Principal, Depends(get_principal)]) -> PrincipalOut:
    return PrincipalOut(
        user_id=principal.user_id,
        tenant_id=principal.tenant_id,
        allowed_locations=list(principal.allowed_locations),
        role_codes=list(principal.role_codes),
        permissions=list(principal.permissions),
    )


@router.get("/me/permissions", response_model=list[str])
async def get_my_permissions(
    principal: Annotated[Principal, Depends(get_principal)],
) -> list[str]:
    return sorted(principal.permissions)


@router.post("/users", response_model=UserOut, status_code=status.HTTP_201_CREATED)
async def create_user(payload: UserCreate) -> UserOut:
    user_id = await _identity.create_user(payload)
    with tenant_session(str(uuid.uuid4())) as session:
        user = UserRepositoryImpl().get(user_id)
        if user is None:  # pragma: no cover - just created
            raise RuntimeError("user not found after creation")
        return UserOut.model_validate(user)


@router.post(
    "/tenants/{tenant_id}/memberships",
    response_model=TenantMembershipOut,
    status_code=status.HTTP_201_CREATED,
)
async def add_membership(
    tenant_id: str,
    payload: TenantMembershipCreate,
    principal: Annotated[Principal, Depends(get_principal)],
) -> TenantMembershipOut:
    require_permission(principal, "identity.memberships.create")
    membership_id = await _identity.create_tenant_membership(tenant_id, payload)
    with tenant_session(tenant_id) as session:
        membership = TenantMembershipRepositoryImpl().get(membership_id)
        if membership is None:  # pragma: no cover - just created
            raise RuntimeError("membership not found after creation")
        return TenantMembershipOut.model_validate(membership)


@router.post("/tenants/{tenant_id}/roles", response_model=RoleOut, status_code=status.HTTP_201_CREATED)
async def create_role(
    tenant_id: str,
    payload: RoleCreate,
    principal: Annotated[Principal, Depends(get_principal)],
) -> RoleOut:
    require_permission(principal, "identity.roles.create")
    await _identity.create_role(tenant_id, payload)
    with tenant_session(tenant_id) as session:
        role = RoleRepositoryImpl().get_by_code(tenant_id, payload.code)
        if role is None:
            raise RuntimeError("role not found after creation")
        permissions = list(RoleRepositoryImpl().list_permission_codes(str(role.id)))
    return RoleOut.model_validate(role).model_copy(update={"permissions": permissions})


@router.post("/role-assignments", status_code=status.HTTP_201_CREATED)
async def assign_role(
    payload: RoleAssignmentCreate,
    principal: Annotated[Principal, Depends(get_principal)],
) -> dict[str, str]:
    require_permission(principal, "identity.roles.assign")
    assignment_id = await _identity.assign_role(payload)
    return {"id": assignment_id}