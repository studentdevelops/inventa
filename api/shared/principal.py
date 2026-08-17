"""Authenticated principal (request context) and tenant scope.

ARCHITECTURE NOTE: Every request must produce a `Principal` instance
that carries:

- `user_id`
- `tenant_id`
- `allowed_locations`
- `role_codes`
- `permissions`
- `request_id`
- `correlation_id`

Repository and application-service code MUST receive a `Principal`
and MUST NOT read tenant/location from raw request data.
"""

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Principal:
    """Authenticated principal extracted from the request.

    Permissions are sourced from the JWT claims issued at login and
    refreshed on token rotation. For tenants with very large role
    matrices, a server-side permission cache can be layered in later;
    the JWT claim approach keeps the skeleton self-contained.
    """

    user_id: str
    tenant_id: str
    allowed_locations: tuple[str, ...] = field(default_factory=tuple)
    role_codes: tuple[str, ...] = field(default_factory=tuple)
    permissions: frozenset[str] = field(default_factory=frozenset)
    request_id: str = ""
    correlation_id: str = ""
    raw_claims: dict[str, Any] = field(default_factory=dict)

    def in_location(self, location_id: str) -> bool:
        """Return True if the principal may operate in this location."""
        if not self.allowed_locations:
            return True
        return location_id in self.allowed_locations

    def has_permission(self, code: str) -> bool:
        return code in self.permissions

    def has_any_role(self, *codes: str) -> bool:
        return any(code in self.role_codes for code in codes)
