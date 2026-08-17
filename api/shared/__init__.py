"""SHARED KERNEL — cross-cutting infrastructure and contracts.

ARCHITECTURE NOTE: This package is the ONLY place where generic
infrastructure concerns (DB, Redis, storage, queue, observability,
auth context, idempotency, tenancy, error contracts) are implemented.

All bounded contexts under `api/<context>/` MUST use these abstractions
instead of importing clients directly.
"""

from .config import Settings, get_settings

__all__ = ["Settings", "get_settings"]
