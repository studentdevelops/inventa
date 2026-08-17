"""Alembic migration environment.

ARCHITECTURE NOTE: The migration directory `api/migrations/versions/`
is the source of truth for the database schema. Every migration
must be dependency-ordered — no DDL statement may reference a
table, type, function or constraint that has not yet been created
in an earlier migration. The implementing team must enforce this
with a CI check that lists migrations in topological order.
"""

from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool

from ..shared.config import get_settings
from ..shared.db import Base

# Importing every bounded context ensures all models are registered
# on `Base.metadata` before autogenerate runs.
from ..identity import models  # noqa: F401
from ..organization import models  # noqa: F401
from ..catalog import models  # noqa: F401
from ..inventory import models  # noqa: F401
from ..procurement import models  # noqa: F401
from ..sales import models  # noqa: F401
from ..pos import models  # noqa: F401
from ..billing import models  # noqa: F401
from ..compliance import models  # noqa: F401
from ..files import models  # noqa: F401
from ..audit import models  # noqa: F401


config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def _engine_url() -> str:
    return get_settings().database_url


def run_migrations_offline() -> None:
    """Run migrations in offline mode."""
    context.configure(
        url=_engine_url(),
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in online mode."""
    cfg = config.get_section(config.config_ini_section) or {}
    cfg["sqlalchemy.url"] = _engine_url()
    connectable = engine_from_config(
        cfg,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
        )
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
