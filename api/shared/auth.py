"""Authorization scope helpers.

ARCHITECTURE NOTE: All authorization checks MUST go through this module
or through `Principal.has_permission` / `Principal.has_any_role`. The
UI gating is NOT a security boundary; the API routes and the application
services are.

This module also owns the FastAPI `get_principal` dependency which
decodes the JWT from the `Authorization: Bearer` header (or the
`inventa_session` cookie) into a `Principal`.
"""

from datetime import datetime, timedelta, timezone
from typing import Annotated

from fastapi import Depends, Request
from jose import JWTError, jwt
from jose.exceptions import ExpiredSignatureError

from .config import get_settings
from .errors import (
    DomainError,
    LocationForbiddenError,
    TenantMismatchError,
)
from .principal import Principal

ACCESS_TOKEN_TYPE = "access"
REFRESH_TOKEN_TYPE = "refresh"
SESSION_COOKIE = "inventa_session"


class AuthenticationError(DomainError):
    code = "UNAUTHENTICATED"
    http_status = 401


class AuthorizationError(DomainError):
    code = "FORBIDDEN"
    http_status = 403


def _decode_token(token: str) -> dict:
    """Decode a JWT and validate its type claim. Raises JWTError on failure."""
    settings = get_settings()
    claims = jwt.decode(token, settings.jwt_secret, algorithms=["HS256"])
    return claims


def build_principal_from_claims(claims: dict, request_id: str = "") -> Principal:
    """Construct a `Principal` from decoded JWT claims."""
    return Principal(
        user_id=claims["sub"],
        tenant_id=claims["tenant_id"],
        allowed_locations=tuple(claims.get("allowed_locations", [])),
        role_codes=tuple(claims.get("role_codes", [])),
        permissions=frozenset(claims.get("permissions", [])),
        request_id=request_id,
        correlation_id=request_id,
        raw_claims=claims,
    )


async def _extract_principal(request: Request) -> Principal | None:
    """FastAPI dependency that resolves the optional principal from the
    Authorization header or the HttpOnly session cookie."""
    return _extract(request)


def get_principal(
    principal: Annotated[Principal | None, Depends(_extract_principal)],
) -> Principal:
    """FastAPI dependency that resolves the authenticated principal."""
    if principal is None:
        raise AuthenticationError("Authentication required")
    return principal


def _extract(request: Request) -> Principal | None:
    """Resolve the principal from the Authorization header or session cookie."""
    request_id = request.state.request_id if hasattr(request.state, "request_id") else ""
    token = None

    auth_header = request.headers.get("authorization", "")
    if auth_header.lower().startswith("bearer "):
        token = auth_header[7:].strip()

    if token is None:
        token = request.cookies.get(SESSION_COOKIE)

    if not token:
        return None

    try:
        claims = _decode_token(token)
    except ExpiredSignatureError:
        return None
    except JWTError:
        return None

    if claims.get("type") != ACCESS_TOKEN_TYPE:
        return None

    return build_principal_from_claims(claims, request_id)


def require_tenant_match(principal: Principal, tenant_id: str) -> None:
    """Assert that the principal is operating in the claimed tenant."""
    if principal.tenant_id != tenant_id:
        raise TenantMismatchError(f"Principal is not a member of tenant {tenant_id}")


def require_location_access(principal: Principal, location_id: str) -> None:
    """Assert that the principal may operate in the given location."""
    if not principal.in_location(location_id):
        raise LocationForbiddenError(f"Principal is not allowed in location {location_id}")


def require_permission(principal: Principal, code: str) -> None:
    """Assert that the principal has the given permission code."""
    if not principal.has_permission(code):
        raise AuthorizationError(f"Missing permission: {code}")


def require_any_role(principal: Principal, *codes: str) -> None:
    """Assert that the principal has at least one of the given roles."""
    if not principal.has_any_role(*codes):
        raise AuthorizationError(f"None of the required roles present: {', '.join(codes)}")


def require_optional_principal(principal: Principal | None = None) -> Principal | None:
    """Dependency for endpoints that work with or without authentication."""
    return principal


def create_access_token(
    *,
    user_id: str,
    tenant_id: str,
    allowed_locations: list[str],
    role_codes: list[str],
    permissions: list[str],
    expires_in: int | None = None,
) -> tuple[str, int]:
    """Issue a short-lived access token.

    Returns (token, ttl_seconds). The token carries the full principal
    claims so API auth does not require a DB lookup per request.
    """
    settings = get_settings()
    ttl = expires_in or settings.jwt_access_ttl_seconds
    now = datetime.now(timezone.utc)
    claims = {
        "sub": str(user_id),
        "tenant_id": str(tenant_id),
        "allowed_locations": allowed_locations,
        "role_codes": role_codes,
        "permissions": permissions,
        "type": ACCESS_TOKEN_TYPE,
        "iat": now,
        "exp": now + timedelta(seconds=ttl),
    }
    token = jwt.encode(claims, settings.jwt_secret, algorithm="HS256")
    return token, ttl


def create_refresh_token(user_id: str, tenant_id: str) -> str:
    """Issue a long-lived refresh token for token rotation."""
    settings = get_settings()
    now = datetime.now(timezone.utc)
    claims = {
        "sub": str(user_id),
        "tenant_id": str(tenant_id),
        "type": REFRESH_TOKEN_TYPE,
        "iat": now,
        "exp": now + timedelta(seconds=settings.jwt_refresh_ttl_seconds),
    }
    return jwt.encode(claims, settings.jwt_secret, algorithm="HS256")


def decode_refresh_token(token: str) -> dict:
    """Decode and validate a refresh token. Raises JWTError on failure."""
    settings = get_settings()
    claims = jwt.decode(token, settings.jwt_secret, algorithms=["HS256"])
    if claims.get("type") != REFRESH_TOKEN_TYPE:
        raise JWTError("Not a refresh token")
    return claims


def build_session_cookie(token: str, max_age: int) -> dict:
    """Build kwargs for setting the HttpOnly session cookie."""
    settings = get_settings()
    secure = settings.environment != "development"
    return {
        "key": SESSION_COOKIE,
        "value": token,
        "max_age": max_age,
        "httponly": True,
        "secure": secure,
        "samesite": "lax",
        "path": "/",
    }