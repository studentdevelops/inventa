"""Background jobs module.

ARCHITECTURE NOTE: This module owns the handlers that run async
work. Each handler is idempotent on its `idempotency_key` arg.

Jobs are placed in `api/jobs/handlers/`. The dispatcher is
configured in `api/shared/worker.py`.
"""

from . import handlers  # noqa: F401
