"""Organization bounded context.

ARCHITECTURE NOTE: Owns:
- `tenants`            (root commercial account)
- `domains`            (retail / wholesale / producer)
- `tenant_domains`     (which domains a tenant subscribes to)
- `locations`          (stores, warehouses, plants, hubs, virtual)
- `bins`               (sub-location storage positions)

This is the root of the tenancy hierarchy. All other bounded contexts
reference `tenant_id` and `location_id`.
"""

from . import models, repositories, schemas, services, routes

__all__ = ["models", "repositories", "schemas", "services", "routes"]
