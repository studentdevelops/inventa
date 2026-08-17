"""Dependency-injection container.

ARCHITECTURE NOTE: All long-lived collaborators (engine, redis, queue,
storage, outbox, idempotency store, payment/tax/OCR adapters) MUST be
resolved through this container. Module-level globals are forbidden
for collaborators that require configuration.

The container wires the concrete adapters lazily on first resolve.
Adapters can be swapped at test time via `bind` / `override`.
"""

from typing import Any

from . import db as _db


class Container:
    """DI container with lazy singleton collaborators.

    Lifetime is singleton by default; instances are created on first
    `resolve` unless overridden in tests via `override`.
    """

    def __init__(self) -> None:
        self._bindings: dict[str, Any] = {}
        self._factories: dict[str, Any] = {}
        self._singletons: dict[str, Any] = {}
        self._overrides: dict[str, Any] = {}

    def bind(self, key: str, instance: Any) -> None:
        """Bind a concrete instance (factory registration)."""
        self._bindings[key] = instance

    def factory(self, key: str, fn: Any) -> None:
        """Register a lazy factory for a key."""
        self._factories[key] = fn

    def override(self, key: str, instance: Any) -> None:
        """Swap a binding at test time. Cleared by `reset_overrides`."""
        self._overrides[key] = instance

    def resolve(self, key: str) -> Any:
        if key in self._overrides:
            return self._overrides[key]
        if key in self._singletons:
            return self._singletons[key]
        if key in self._bindings:
            instance = self._bindings[key]
            self._singletons[key] = instance
            return instance
        if key in self._factories:
            instance = self._factories[key]()
            self._singletons[key] = instance
            return instance
        raise KeyError(f"DI binding missing: {key}")

    def reset_overrides(self) -> None:
        self._overrides.clear()

    def clear_singletons(self) -> None:
        self._singletons.clear()


_container: Container | None = None


def _build_container() -> Container:
    """Wire the default collaborators into a new container."""
    container = Container()

    container.bind("engine", _db.get_engine())
    container.bind("session_factory", _db.get_session_factory())

    from . import events, idempotency, queue, redis_client, storage

    container.bind("outbox", events.get_outbox())
    container.bind("idempotency_store", idempotency.get_idempotency_store())
    container.bind("queue", queue.get_queue())
    container.bind("redis", redis_client.get_redis())
    container.bind("storage", storage.get_storage())

    return container


def get_container() -> Container:
    """Return the global container, building it on first use."""
    global _container
    if _container is None:
        _container = _build_container()
    return _container


def reset_container() -> None:
    """Rebuild the global container (used by tests)."""
    global _container
    _container = None