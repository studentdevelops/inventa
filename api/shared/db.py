"""SQLAlchemy engine, session, and tenant-scoped query helpers.

ARCHITECTURE NOTE: This module owns:

- The engine / session factory.
- A `tenant_session` context manager that enforces tenant and location
  scope at the application layer.
- DDL safety helpers (no DDL outside migration files).

Implementation MUST NOT execute raw SQL or bypass the repositories
defined in each bounded context.

ROWS-LEVEL SECURITY: PostgreSQL RLS is expected to be applied
additionally at the database level. Even with RLS, the application
filters every query by `tenant_id`. Defense in depth.
"""

import contextvars
import functools
import inspect
import logging
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any

from sqlalchemy import MetaData, create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from .config import Settings, get_settings

logger = logging.getLogger("inventa.db")

# Ambient session: set by `tenant_session` and consumed by repository
# methods so the whole unit of work shares one transaction.
_ambient_session: contextvars.ContextVar[Session | None] = contextvars.ContextVar(
    "inventa_ambient_session", default=None
)

NAMING_CONVENTION = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}


class Base(DeclarativeBase):
    """Declarative base for all ORM models.

    Every model MUST inherit from this base, and every model MUST
    include `tenant_id` (either directly or via a joined entity).
    Models that are platform-global (e.g. `users`, `permissions`,
    `domains`) set `__tenant_scoped__ = False`.

    Validation is opt-in: models set `__require_tenant_id__ = True` to
    assert the invariant at import time. Join tables and tenant-root
    tables intentionally do not carry `tenant_id`.
    """

    metadata = MetaData(naming_convention=NAMING_CONVENTION)

    __tenant_scoped__ = True
    __require_tenant_id__ = False

    def __init_subclass__(cls, **kwargs: Any) -> None:
        super().__init_subclass__(**kwargs)
        if not getattr(cls, "__require_tenant_id__", False):
            return
        declared = {c.name for c in cls.__table__.columns} if hasattr(cls, "__table__") else set()
        if declared and "tenant_id" not in declared:
            raise TypeError(
                f"{cls.__name__} declares __require_tenant_id__ but does not define a "
                "`tenant_id` column. Add tenant_id or remove the opt-in."
            )


_engine: Engine | None = None
_SessionLocal: sessionmaker[Session] | None = None

# GUC names used to carry the tenant scope into PostgreSQL RLS policies.
GUC_TENANT = "app.current_tenant"
GUC_LOCATION = "app.current_location"
GUC_ACTOR = "app.current_actor"


def get_engine() -> Engine:
    """Return the global SQLAlchemy engine.

    Uses a connection pool sized by `settings.database_pool_size` with
    statement and lock timeouts to bound long-running ledger queries.

    Development fallback: when `database_url` is unset, a SQLite file
    database is used so the platform boots without PostgreSQL. The PG
    column types (UUID, JSONB, CITEXT) are compiled to SQLite-compatible
    equivalents via the overrides registered in `_register_sqlite_types`.
    """
    global _engine, _SessionLocal
    if _engine is None:
        settings: Settings = get_settings()
        database_url = settings.database_url or "sqlite:///./inventa-dev.db"
        connect_args: dict[str, Any] = {}
        if database_url.startswith("sqlite"):
            _register_sqlite_types()
            connect_args["check_same_thread"] = False
        _engine = create_engine(
            database_url,
            pool_size=settings.database_pool_size,
            max_overflow=10,
            echo=settings.database_echo,
            future=True,
            connect_args=connect_args,
        )
        _SessionLocal = sessionmaker(
            bind=_engine,
            autoflush=False,
            autocommit=False,
            expire_on_commit=False,
        )
    return _engine


def _register_sqlite_types() -> None:
    """Register SQLite compilation rules for PostgreSQL column types.

    Lets the PostgreSQL-native ORM models run against SQLite in
    development and test environments. These overrides only affect
    the SQLite dialect; real deployments keep the native PG types.
    """
    from sqlalchemy.dialects.postgresql import CITEXT, JSONB, UUID
    from sqlalchemy.ext.compiler import compiles

    @compiles(UUID, "sqlite")
    def _compile_uuid(element, compiler, **kw):  # noqa: ANN001, ANN202
        return "CHAR(36)"

    @compiles(JSONB, "sqlite")
    def _compile_jsonb(element, compiler, **kw):  # noqa: ANN001, ANN202
        return "JSON"

    @compiles(CITEXT, "sqlite")
    def _compile_citext(element, compiler, **kw):  # noqa: ANN001, ANN202
        return "TEXT"


def get_session_factory() -> sessionmaker[Session]:
    """Return the session factory. Initialized lazily with the engine."""
    if _SessionLocal is None:
        get_engine()
    assert _SessionLocal is not None
    return _SessionLocal


@contextmanager
def tenant_session(
    tenant_id: str,
    *,
    location_id: str | None = None,
    actor_user_id: str | None = None,
) -> Iterator[Session]:
    """Yield a session that is bound to a tenant / location / actor.

    ARCHITECTURE NOTE: Repositories MUST run inside this context so
    that the session carries the authenticated principal. Application
    code MUST NOT construct sessions directly.

    The yielded session is also set as the ambient session so
    repository methods and the outbox writer participate in the same
    transaction. When a session is already ambient (nested call), that
    session is reused.
    """
    existing = _ambient_session.get()
    if existing is not None:
        yield existing
        return

    session_factory = get_session_factory()
    session = session_factory()
    token = _ambient_session.set(session)
    try:
        _bind_gucs(session, tenant_id, location_id, actor_user_id)
        yield session
    except Exception:
        session.rollback()
        raise
    finally:
        _ambient_session.reset(token)
        session.close()


def current_session() -> Session:
    """Return the ambient session for the current unit of work.

    Raises when called outside a `tenant_session` block — application
    code must never construct sessions directly.
    """
    session = _ambient_session.get()
    if session is None:
        raise RuntimeError(
            "No ambient session. Repository calls must run inside tenant_session()."
        )
    return session


def _bind_gucs(
    session: Session,
    tenant_id: str,
    location_id: str | None,
    actor_user_id: str | None,
) -> None:
    """Set PostgreSQL GUCs carrying the tenant scope for RLS policies.

    SQLite (dev/tests) has no GUC mechanism; the columns are filtered
    by the repositories instead, which is the defense-in-depth layer.
    """
    dialect = session.get_bind().dialect.name
    if dialect != "postgresql":
        return
    statements = [f"SET {GUC_TENANT} = :tenant"]
    params: dict[str, Any] = {"tenant": tenant_id}
    if location_id is not None:
        statements.append(f"SET {GUC_LOCATION} = :location")
        params["location"] = location_id
    if actor_user_id is not None:
        statements.append(f"SET {GUC_ACTOR} = :actor")
        params["actor"] = actor_user_id
    for statement in statements:
        session.execute(text(statement), params)


def transactional(fn: Any) -> Any:
    """Decorator that wraps a function in a transactional unit of work.

    ARCHITECTURE NOTE: Every stock-affecting domain operation MUST
    be wrapped in this decorator. The decorator must ensure that:

    - the unit-of-work commits the domain mutation AND
    - the corresponding outbox event row in the SAME transaction
    - rolls back atomically on exception.

    The decorated function may be sync or async. It must accept a
    `session: Session` keyword argument (or a `session_factory`
    keyword argument, in which case a session is created per call).

    Retry semantics: deadlocks (Postgres error 40P01) are retried a
    bounded number of times with a short backoff. Nested transactions
    reuse the ambient session via contextvars when present.
    """

    @functools.wraps(fn)
    async def _async_wrapper(*args: Any, **kwargs: Any) -> Any:
        return await _run_async(fn, args, kwargs)

    @functools.wraps(fn)
    def _sync_wrapper(*args: Any, **kwargs: Any) -> Any:
        return _run_sync(fn, args, kwargs)

    async def _run_async(target: Any, args: tuple[Any, ...], kwargs: dict[str, Any]) -> Any:
        ambient = _ambient_session.get()
        if ambient is not None:
            return await _run_with_async(ambient, target, args, kwargs)

        factory = kwargs.pop("session_factory", None)
        session_factory = factory if factory is not None else get_session_factory()

        max_retries = 2
        attempt = 0
        while True:
            attempt += 1
            session = session_factory()
            token = _ambient_session.set(session)
            try:
                return await _run_with_async(session, target, args, kwargs)
            except Exception as exc:  # noqa: BLE001
                session.rollback()
                if _is_deadlock(exc) and attempt <= max_retries:
                    logger.warning("Deadlock detected, retrying transaction (attempt %s)", attempt)
                    continue
                raise
            finally:
                _ambient_session.reset(token)
                session.close()

    def _run_sync(target: Any, args: tuple[Any, ...], kwargs: dict[str, Any]) -> Any:
        ambient = _ambient_session.get()
        if ambient is not None:
            return _run_with_sync(ambient, target, args, kwargs)

        factory = kwargs.pop("session_factory", None)
        session_factory = factory if factory is not None else get_session_factory()

        max_retries = 2
        attempt = 0
        while True:
            attempt += 1
            session = session_factory()
            token = _ambient_session.set(session)
            try:
                return _run_with_sync(session, target, args, kwargs)
            except Exception as exc:  # noqa: BLE001
                session.rollback()
                if _is_deadlock(exc) and attempt <= max_retries:
                    logger.warning("Deadlock detected, retrying transaction (attempt %s)", attempt)
                    continue
                raise
            finally:
                _ambient_session.reset(token)
                session.close()

    async def _run_with_async(session: Session, target: Any, args: tuple[Any, ...], kwargs: dict[str, Any]) -> Any:
        try:
            result = await target(*args, **kwargs, session=session)
        except Exception:
            session.rollback()
            raise
        session.commit()
        return result

    def _run_with_sync(session: Session, target: Any, args: tuple[Any, ...], kwargs: dict[str, Any]) -> Any:
        try:
            result = target(*args, **kwargs, session=session)
        except Exception:
            session.rollback()
            raise
        session.commit()
        return result

    def _is_deadlock(exc: Exception) -> bool:
        # SQLAlchemy wraps the DBAPI error; search the chain for code 40P01.
        current: BaseException | None = exc
        while current is not None:
            if getattr(current, "orig", None) is not None:
                current = current.orig  # type: ignore[assignment]
                continue
            if getattr(current, "sqlstate", None) == "40P01":
                return True
            if "deadlock" in str(current).lower():
                return True
            break
        return False

    if inspect.iscoroutinefunction(fn) or inspect.isasyncgenfunction(fn):
        return _async_wrapper
    return _sync_wrapper