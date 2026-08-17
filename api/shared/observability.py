"""Structured logging, metrics, and tracing primitives.

ARCHITECTURE NOTE: All modules MUST log through this package. No
`print`, no manual `logging.getLogger(__name__)` outside this package.

A `request_id` / `trace_id` MUST be propagated from the API layer
through the database session, the queue, and external calls.
"""

import logging
import sys
from collections.abc import Iterator
from contextlib import contextmanager, nullcontext
from typing import Any

from .config import get_settings

# Keys that are never logged verbatim (secrets / PII).
REDACT_KEYS = {
    "password",
    "access_token",
    "refresh_token",
    "authorization",
    "api_key",
    "secret",
    "token",
    "card_number",
    "cvv",
    "pan",
    "bank_account",
}

_loggers: dict[str, logging.Logger] = {}


def _redact(data: dict[str, Any]) -> dict[str, Any]:
    """Return a copy of `data` with sensitive keys masked."""
    redacted: dict[str, Any] = {}
    for key, value in data.items():
        if key.lower() in REDACT_KEYS:
            redacted[key] = "[REDACTED]"
        elif isinstance(value, dict):
            redacted[key] = _redact(value)
        elif isinstance(value, list):
            redacted[key] = [_redact(item) if isinstance(item, dict) else item for item in value]
        else:
            redacted[key] = value
    return redacted


def _configure_structlog() -> None:
    """Configure the global structlog pipeline (idempotent)."""
    if _configure_structlog._done:  # type: ignore[attr-defined]
        return
    try:
        import structlog

        settings = get_settings()
        structlog.configure(
            processors=[
                structlog.contextvars.merge_contextvars,
                structlog.processors.add_log_level,
                structlog.processors.TimeStamper(fmt="iso"),
                structlog.processors.StackInfoRenderer(),
                structlog.processors.format_exc_info,
                structlog.processors.JSONRenderer(),
            ],
            wrapper_class=structlog.make_filtering_bound_logger(
                getattr(logging, settings.log_level.upper(), logging.INFO)
            ),
            logger_factory=structlog.PrintLoggerFactory(file=sys.stdout),
        )
        _configure_structlog._done = True  # type: ignore[attr-defined]
    except ImportError:
        _configure_structlog._done = True  # type: ignore[attr-defined]


_configure_structlog._done = False  # type: ignore[attr-defined]


def get_logger(name: str) -> logging.Logger:
    """Return a configured logger for the module `name`."""
    if name in _loggers:
        return _loggers[name]

    try:
        import structlog

        _configure_structlog()
        logger = structlog.get_logger(name)  # type: ignore[attr-defined]
    except ImportError:
        logger = logging.getLogger(name)

    _loggers[name] = logger
    return logger


_metrics_enabled = False


def record_metric(
    name: str,
    value: float,
    *,
    tags: dict[str, str] | None = None,
) -> None:
    """Record a counter / gauge / histogram observation.

    Uses the Prometheus client when installed. Failures are swallowed —
    metrics must never break a request.
    """
    global _metrics_enabled
    try:
        from prometheus_client import Counter, Gauge, Histogram
    except ImportError:
        return

    settings = get_settings()
    full_name = f"{settings.metrics_namespace}_{name}"

    if not _metrics_enabled:
        _metrics_enabled = True
        _metrics_registry: dict[str, Any] = {}
    else:  # pragma: no cover - module attribute set above
        _metrics_registry = globals().setdefault("_metrics_registry", {})

    if full_name not in _metrics_registry:
        if full_name.startswith(f"{settings.metrics_namespace}_hist"):
            metric: Any = Histogram(full_name, full_name, labelnames=list(tags or {}))
        elif full_name.startswith(f"{settings.metrics_namespace}_gauge"):
            metric = Gauge(full_name, full_name, labelnames=list(tags or {}))
        else:
            metric = Counter(full_name, full_name, labelnames=list(tags or {}))
        _metrics_registry[full_name] = metric
    else:
        metric = _metrics_registry[full_name]

    try:
        if tags:
            metric.labels(**tags).inc(value)
        else:
            metric.inc(value)
    except Exception:  # noqa: BLE001
        pass


@contextmanager
def trace_span(name: str, attributes: dict[str, Any] | None = None) -> Iterator[Any]:
    """Open a tracing span.

    Uses the OpenTelemetry SDK when configured; otherwise a no-op
    context manager so the span lifecycle is always safe to use.
    """
    settings = get_settings()
    if not settings.otel_exporter_otlp_endpoint:
        yield nullcontext()
        return

    try:
        from opentelemetry import trace

        tracer = trace.get_tracer("inventa")
        with tracer.start_as_current_span(name, attributes=attributes or {}) as span:
            yield span
    except Exception:  # noqa: BLE001
        yield nullcontext()