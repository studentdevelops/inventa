"""Migration ordering schema.

ARCHITECTURE NOTE: The migration directory is dependency-ordered.
Every migration file name MUST follow the pattern:

    YYYYMMDD_HHMMSS_<module_slug>_<description>.py

A migration MUST NOT reference a table, type, function or
constraint that has not yet been created in an earlier migration.

The skeleton lists the planned migration slices. Each slice
becomes its own file in `api/migrations/versions/`.

The implementing team must:

1. Generate each slice via Alembic, then manually adjust to
   express the documented invariants (e.g. partition splits).
2. Run a clean-database bootstrap test from zero to latest schema
   as part of CI.
3. Treat each migration as having a documented rollback story.
"""
