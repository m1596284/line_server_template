# 1. Python standard library
import os
import sys
from logging.config import fileConfig

# 2. Third-party libraries
from alembic import context
from sqlalchemy import engine_from_config, pool

# Update path: go up three levels to reach project root
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
sys.path.append(project_root)

try:
    from dotenv import load_dotenv

    # Load .env file from project root
    load_dotenv(os.path.join(project_root, '.env'))
except ImportError:
    print("python-dotenv not installed, using system environment variables")

# 3. Local application - infrastructure and configuration
from infrastructure.database.base import Base

# 4. Manual import of all domain models (controlled approach)
try:
    # Import all defined models
    from domains.message_processing.models.function_log import FunctionLog
    from domains.message_processing.models.message import MessageRecord
    from domains.user_management.models.user import User

    # If you have new domain models, please add imports here
    # from domains.new_domain.models.new_model import NewModel

    target_metadata = Base.metadata
    print(f"✅ Successfully imported models, found {len(Base.metadata.tables)} tables")

except ImportError as e:
    print(f"❌ Error importing models: {e}")
    target_metadata = None


# Other configurations remain unchanged
config = context.config


def get_database_url():
    db_host = os.getenv("DB_HOST")
    db_port = os.getenv("DB_PORT")
    db_name = os.getenv("DB_NAME")
    db_user = os.getenv("DB_USER")
    db_password = os.getenv("DB_PASSWORD")

    database_url = os.getenv("DATABASE_URL")
    if database_url:
        return database_url

    return f"postgresql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"


database_url = get_database_url()
print(f"Using database URL: {database_url}")
config.set_main_option("sqlalchemy.url", database_url)

if config.config_file_name is not None:
    fileConfig(config.config_file_name)


def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
