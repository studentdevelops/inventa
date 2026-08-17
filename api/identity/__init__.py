"""Identity bounded context.

ARCHITECTURE NOTE: This module owns:

- `users`             (global identity)
- `tenant_memberships` (which tenants a user belongs to)
- `roles`             (per-tenant role definitions)
- `permissions`       (catalog of permission codes)
- `role_permissions`  (role -> permission mapping)
- `role_assignments`  (who holds what role, with scope GLOBAL or LOCATION)

Tenant records themselves live in `api/organization/`. This avoids
the circular dependency where identity would need the tenant to exist
in order to create a membership.
"""

from . import models, repositories, schemas, services, routes

__all__ = ["models", "repositories", "schemas", "services", "routes"]
