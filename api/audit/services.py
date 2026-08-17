"""Audit application services."""

from .schemas import AuditEventCreate, AuditEventOut


class AuditService:
    """Append-only audit recorder."""

    async def record(self, tenant_id: str, actor_user_id: str | None, command: AuditEventCreate) -> None:
        """Record an audit event.

        TODO(implementation):
        - Validate that the event_type is in the audited catalog.
        - Capture before/after diffs for sensitive mutations.
        - Propagate `request_id` for traceability.
        """
        raise NotImplementedError

    async def list_for_entity(
        self, tenant_id: str, entity_type: str, entity_id: str
    ) -> list[AuditEventOut]:
        raise NotImplementedError

    async def list_for_tenant(self, tenant_id: str) -> list[AuditEventOut]:
        raise NotImplementedError
