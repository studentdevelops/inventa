"""Redis client wrapper.

ARCHITECTURE NOTE: Redis is used for:
- session cache
- rate limiting
- short-lived read models (catalog snapshot, item lookup)
- queue broker (if `queue_backend == "arq"`)

Repositories MUST NOT use Redis directly to store authoritative state.
Authoritative state lives in PostgreSQL.
"""

import json
import logging
from typing import Any

from .config import get_settings

logger = logging.getLogger("inventa.redis")


class RedisClient:
    """Thin wrapper around a Redis connection.

    Keys are namespaced as `inventa:{tenant_id}:{key}` where a tenant
    scope is provided. The client is lazily initialized so the app can
    boot without a running Redis; every operation degrades gracefully
    to a no-op / None when Redis is unavailable.
    """

    def __init__(self) -> None:
        self._settings = get_settings()
        self._client: Any = None

    def _get(self) -> Any:  # noqa: ANN401
        if self._client is not None:
            return self._client
        if not self._settings.redis_url:
            return None
        try:
            import redis

            self._client = redis.Redis.from_url(
                self._settings.redis_url,
                decode_responses=False,
                socket_timeout=2,
                socket_connect_timeout=2,
            )
        except ImportError:
            self._client = None
        return self._client

    def _key(self, key: str, tenant_id: str | None = None) -> str:
        if tenant_id:
            return f"inventa:{tenant_id}:{key}"
        return f"inventa:{key}"

    def get(self, key: str, tenant_id: str | None = None) -> Any:  # noqa: ANN401
        client = self._get()
        if client is None:
            return None
        try:
            value = client.get(self._key(key, tenant_id))
            if value is None:
                return None
            try:
                return json.loads(value)
            except (TypeError, json.JSONDecodeError):
                return value
        except Exception as exc:  # noqa: BLE001
            logger.warning("redis get failed: %s", exc)
            return None

    def set(self, key: str, value: Any, ex: int | None = None, tenant_id: str | None = None) -> None:  # noqa: ANN401
        client = self._get()
        if client is None:
            return
        try:
            payload = json.dumps(value) if not isinstance(value, (bytes, str)) else value
            client.set(self._key(key, tenant_id), payload, ex=ex)
        except Exception as exc:  # noqa: BLE001
            logger.warning("redis set failed: %s", exc)

    def delete(self, key: str, tenant_id: str | None = None) -> None:
        client = self._get()
        if client is None:
            return
        try:
            client.delete(self._key(key, tenant_id))
        except Exception as exc:  # noqa: BLE001
            logger.warning("redis delete failed: %s", exc)

    def incr(self, key: str, amount: int = 1, tenant_id: str | None = None) -> int:
        client = self._get()
        if client is None:
            return 0
        try:
            return int(client.incr(self._key(key, tenant_id), amount))
        except Exception as exc:  # noqa: BLE001
            logger.warning("redis incr failed: %s", exc)
            return 0

    def acquire_lock(self, key: str, ttl_seconds: int, tenant_id: str | None = None) -> bool:
        """Best-effort distributed lock using SET NX EX."""
        client = self._get()
        if client is None:
            return True  # no Redis -> no cross-process coordination available
        try:
            return bool(client.set(self._key(key, tenant_id), "1", nx=True, ex=ttl_seconds))
        except Exception as exc:  # noqa: BLE001
            logger.warning("redis lock failed: %s", exc)
            return True


_redis: RedisClient | None = None


def get_redis() -> RedisClient:
    """Return the singleton Redis wrapper."""
    global _redis
    if _redis is None:
        _redis = RedisClient()
    return _redis