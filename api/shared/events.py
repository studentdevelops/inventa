"""Outbox pattern and event envelope.

ARCHITECTURE NOTE: All material domain mutations must write a row
to `outbox_events` IN THE SAME transaction as the mutation. The
async dispatcher (`api/integrations/webhooks/`) reads from the
outbox and publishes to webhooks, notifications, and analytics.

External callers MUST NOT receive the `outbox_events` table directly.
They subscribe through `webhook_subscriptions` and receive signed
events of the form:

```json
{
  "event_id": "uuid",
  "event_type": "sales.invoice.created",
  "event_version": 1,
  "occurred_at": "2026-08-17T08:00:00Z",
  "tenant_id": "uuid",
  "aggregate_type": "sales_invoice",
  "aggregate_id": "uuid",
  "payload": { ... }
}
```
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

from sqlalchemy import Column, DateTime, Integer, String, Text, func
from sqlalchemy.dialects.postgresql import JSONB, UUID

from .db import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class OutboxEvent(Base):
    """Transactional outbox table. Appended in the SAME transaction
    as the domain mutation that produced the event."""

    __tablename__ = "outbox_events"

    id = Column(UUID(as_uuid=True), primary_key=True)
    event_id = Column(String, unique=True, nullable=False)
    event_type = Column(String, nullable=False, index=True)
    event_version = Column(Integer, nullable=False, default=1)
    occurred_at = Column(DateTime(timezone=True), nullable=False, default=utcnow)
    tenant_id = Column(UUID(as_uuid=True), nullable=False, index=True)
    aggregate_type = Column(String, nullable=False)
    aggregate_id = Column(String, nullable=False, index=True)
    payload = Column(JSONB, nullable=False, default=dict)
    published_at = Column(DateTime(timezone=True), nullable=True)
    attempts = Column(Integer, nullable=False, default=0)
    next_attempt_at = Column(DateTime(timezone=True), nullable=True)
    last_error = Column(Text, nullable=True)


@dataclass
class DomainEvent:
    """Base envelope for material domain events.

    Serialization is JSON for now; a schema registry can be layered
    on later without changing the envelope contract.
    """

    event_id: str
    event_type: str
    event_version: int
    occurred_at: datetime
    tenant_id: str
    aggregate_type: str
    aggregate_id: str
    payload: dict[str, Any] = field(default_factory=dict)


class Outbox:
    """Append-only outbox table writer.

    Application services call `outbox.append(event)` inside the same
    transaction as the domain mutation. The ambient session (set by
    `tenant_session`) is used so the outbox row commits atomically
    with the mutation.
    """

    def append(self, event: DomainEvent, *, session: Any = None) -> None:
        """Append an event to the outbox.

        MUST be invoked inside the same database transaction as the
        state mutation that produced the event.
        """
        if session is None:
            from .db import current_session

            session = current_session()

        import uuid as _uuid

        row = OutboxEvent(
            id=_uuid.UUID(event.event_id),
            event_id=event.event_id,
            event_type=event.event_type,
            event_version=event.event_version,
            occurred_at=event.occurred_at,
            tenant_id=_uuid.UUID(event.tenant_id),
            aggregate_type=event.aggregate_type,
            aggregate_id=event.aggregate_id,
            payload=event.payload,
            next_attempt_at=utcnow(),
        )
        session.add(row)


_outbox: Outbox | None = None


def get_outbox() -> Outbox:
    """Return the configured outbox writer."""
    global _outbox
    if _outbox is None:
        _outbox = Outbox()
    return _outbox