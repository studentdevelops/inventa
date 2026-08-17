"""Repository interface for audit."""

from collections.abc import Iterable
from typing import Protocol

from . import models


class AuditRepository(Protocol):
    def append(self, event: models.AuditEvent) -> None: ...
    def list_for_entity(
        self, tenant_id: str, entity_type: str, entity_id: str
    ) -> Iterable[models.AuditEvent]: ...
    def list_for_tenant(
        self, tenant_id: str, *, limit: int, offset: int
    ) -> Iterable[models.AuditEvent]: ...
