"""Background job handlers.

ARCHITECTURE NOTE: Each handler:

1. Receives `tenant_id`, `idempotency_key`, and `payload`.
2. Is idempotent — re-running with the same idempotency_key
   produces the same logical outcome.
3. Propagates `request_id` for tracing.
4. Re-emits events on the outbox if needed.

The skeleton lists the intended jobs. Implementation MUST
stabilize retry / backoff / dead-letter semantics.
"""
