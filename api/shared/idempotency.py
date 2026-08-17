"""Idempotency primitives.

ARCHITECTURE NOTE: The BRD/FSD requires idempotency keys on:
- payments
- inventory postings
- POS sync writes
- upload completion callbacks
- billing upgrades
- webhooks
- bulk imports

`IdempotencyStore` retains the result of the FIRST successful execution
and returns it on subsequent attempts with the same key.

The store is backed by PostgreSQL (authoritative) with an optional
Redis read cache. Reservations use the unique `idempotency_key`
constraint so concurrent callers cannot double-execute.
"""

import uuid
from datetime import datetime, timedelta, timezone
from typing import Any

from sqlalchemy import Column, DateTime, String, func
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.exc import IntegrityError

from .db import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class IdempotencyRecord(Base):
    """Persisted outcome of an idempotent operation."""

    __tablename__ = "idempotency_records"
    __table_args__ = {"postgresql_partition_by": None}

    id = Column(UUID(as_uuid=True), primary_key=True)
    idempotency_key = Column(String, unique=True, nullable=False, index=True)
    tenant_id = Column(UUID(as_uuid=True), nullable=True)
    result = Column(JSONB, nullable=True)
    status = Column(String, nullable=False, default="PENDING")  # PENDING | DONE
    created_at = Column(DateTime(timezone=True), nullable=False, server_default=func.now())
    expires_at = Column(DateTime(timezone=True), nullable=True)


class IdempotencyStore:
    """Stores the outcome of an idempotent operation."""

    def __init__(self, session_factory: Any) -> None:
        self._session_factory = session_factory

    def get_cached(self, key: str) -> dict[str, Any] | None:
        """Return the previously stored result, or None if not executed yet."""
        session = self._session_factory()
        try:
            row = (
                session.query(IdempotencyRecord)
                .filter(IdempotencyRecord.idempotency_key == key)
                .first()
            )
            if row is None or row.status != "DONE":
                return None
            return dict(row.result) if row.result is not None else {}
        finally:
            session.close()

    def cache_result(self, key: str, result: dict[str, Any], ttl_seconds: int) -> None:
        """Persist the result of an idempotent operation."""
        session = self._session_factory()
        try:
            row = (
                session.query(IdempotencyRecord)
                .filter(IdempotencyRecord.idempotency_key == key)
                .first()
            )
            expires = utcnow() + timedelta(seconds=ttl_seconds)
            if row is None:
                session.add(
                    IdempotencyRecord(
                        id=uuid.uuid4(),
                        idempotency_key=key,
                        result=result,
                        status="DONE",
                        expires_at=expires,
                    )
                )
            else:
                row.result = result
                row.status = "DONE"
                row.expires_at = expires
            session.commit()
        finally:
            session.close()

    def reserve(self, key: str, ttl_seconds: int) -> bool:
        """Reserve the key for in-flight execution.

        Returns True if the caller may proceed, False if another
        request already holds the reservation.
        """
        session = self._session_factory()
        try:
            session.add(
                IdempotencyRecord(
                    id=uuid.uuid4(),
                    idempotency_key=key,
                    status="PENDING",
                    expires_at=utcnow() + timedelta(seconds=ttl_seconds),
                )
            )
            session.commit()
            return True
        except IntegrityError:
            session.rollback()
            return False
        finally:
            session.close()


_store: IdempotencyStore | None = None


def get_idempotency_store() -> IdempotencyStore:
    """Return the configured idempotency store (Postgres-backed)."""
    global _store
    if _store is None:
        from .db import get_session_factory

        _store = IdempotencyStore(get_session_factory())
    return _store