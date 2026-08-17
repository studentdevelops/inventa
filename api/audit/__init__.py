"""Audit bounded context.

ARCHITECTURE NOTE: Append-only audit trail. Every write through
the application services MUST emit an audit event when the action
is in the audited-events catalog (BRD/FSD §18.1).

Audit events are NEVER updated or deleted. Mutations use a
correction pattern (`reversal` / `adjustment` / `amendment`).
"""

from . import models, repositories, schemas, services, routes

__all__ = ["models", "repositories", "schemas", "services", "routes"]
