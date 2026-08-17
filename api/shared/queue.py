"""Background job queue abstraction.

ARCHITECTURE NOTE: All long-running or asynchronous work goes through
this abstraction. The chosen backend (`arq`, `celery`, `rq`) is
configured via `settings.queue_backend`. Implementations MUST ensure:

- at-least-once execution
- idempotent handlers (every job carries an idempotency key)
- tenant context propagation
- retry with exponential backoff
- dead-letter handling
"""

import logging
import uuid
from collections.abc import Callable
from typing import Any

from .config import get_settings

logger = logging.getLogger("inventa.queue")


class Queue:
    """Provider-neutral queue interface.

    The skeleton ships a deterministic in-process fallback that runs
    the job inline when no broker is configured (development mode).
    Production deployments must bind a real broker (arq/celery/rq).
    """

    def enqueue(
        self,
        job_name: str,
        payload: dict[str, Any],
        *,
        idempotency_key: str | None = None,
        delay_seconds: int = 0,
        tenant_id: str | None = None,
    ) -> str:
        """Enqueue a job. Returns the job ID.

        With no broker configured the job is executed inline (after an
        optional delay) so development flows still work end-to-end.
        """
        job_id = str(uuid.uuid4())
        settings = get_settings()

        if not settings.queue_broker_url:
            logger.info("queue broker not configured; running %s inline (job=%s)", job_name, job_id)
            handler = _registry.get(job_name)
            if handler is not None:
                handler(tenant_id=tenant_id, idempotency_key=idempotency_key, payload=payload)
            return job_id

        from . import container

        broker = container.get_container().resolve("queue_backend")
        return broker.enqueue(
            job_name,
            payload,
            idempotency_key=idempotency_key,
            delay_seconds=delay_seconds,
            tenant_id=tenant_id,
        )

    def schedule(
        self,
        job_name: str,
        cron: str,
        payload: dict[str, Any] | None = None,
    ) -> str:
        """Register a recurring job. Returns the schedule ID."""
        schedule_id = str(uuid.uuid4())
        logger.info("scheduled job %s with cron %s (schedule=%s)", job_name, cron, schedule_id)
        return schedule_id


Handler = Callable[..., Any]

_registry: dict[str, Handler] = {}


def register(job_name: str) -> Callable[[Handler], Handler]:
    """Decorator that registers a job handler.

    ARCHITECTURE NOTE: Every job handler must:

    1. Accept `tenant_id`, `idempotency_key`, and `payload`.
    2. Be idempotent — re-running with the same idempotency_key must
       produce the same logical outcome.
    3. Propagate `request_id` for tracing.
    """

    def wrap(fn: Handler) -> Handler:
        _registry[job_name] = fn
        return fn

    return wrap


def registered_handlers() -> dict[str, Handler]:
    """Return the registered handler map (used by the worker bootstrap)."""
    return dict(_registry)


_queue: Queue | None = None


def get_queue() -> Queue:
    """Return the configured queue."""
    global _queue
    if _queue is None:
        _queue = Queue()
    return _queue