from logging.config import fileConfig

from alembic import context
from sqlalchemy import create_engine, pool

from app.core.config import settings
from app.models.base import Base

# Importer tous les modèles pour enregistrer leurs tables
# dans Base.metadata.
from app.models.user import User
from app.models.item import Item
from app.models.reservation import Reservation
from app.models.avis import Avis


# Configuration Alembic
config = context.config

# Conserver la configuration des logs définie dans alembic.ini.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Métadonnées de toutes les tables déclarées dans les modèles.
target_metadata = Base.metadata


def run_migrations_offline() -> None:
    """Génère les migrations sans ouvrir de connexion à la base."""

    context.configure(
        url=settings.database_url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Exécute les migrations avec une connexion à la base."""

    connectable = create_engine(
        settings.database_url,
        poolclass=pool.NullPool,
    )

    try:
        with connectable.connect() as connection:
            context.configure(
                connection=connection,
                target_metadata=target_metadata,
                compare_type=True,
            )

            with context.begin_transaction():
                context.run_migrations()
    finally:
        connectable.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()