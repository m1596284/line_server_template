import pytest
import os
import tempfile
import shutil
from pathlib import Path
from unittest.mock import patch, MagicMock
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


@pytest.fixture(scope="session")
def test_env():
    """Test environment configuration"""
    return {
        "DB_HOST": os.getenv("TEST_DB_HOST", "localhost"),
        "DB_PORT": os.getenv("TEST_DB_PORT", "5432"),
        "DB_USER": os.getenv("TEST_DB_USER", "test_user"),
        "DB_PASSWORD": os.getenv("TEST_DB_PASSWORD", "test_password"),
        "DB_NAME": os.getenv("TEST_DB_NAME", "test_database"),
        "LOG_LEVEL": "DEBUG",
        "LOG_PRETTY_PRINT": "true",
    }


@pytest.fixture
def temp_dir():
    """Create temporary directory"""
    temp_path = Path(tempfile.mkdtemp())
    yield temp_path
    shutil.rmtree(temp_path)


@pytest.fixture
def mock_logger():
    """Mock logger"""
    logger = MagicMock()
    logger.info = MagicMock()
    logger.error = MagicMock()
    logger.warning = MagicMock()
    logger.debug = MagicMock()
    return logger


@pytest.fixture
def mock_subprocess():
    """Mock subprocess"""
    with patch('subprocess.run') as mock_run:
        # Default success response
        mock_result = MagicMock()
        mock_result.returncode = 0
        mock_result.stdout = "success"
        mock_result.stderr = ""
        mock_run.return_value = mock_result
        yield mock_run


@pytest.fixture
def sample_migration_files(temp_dir):
    """Create sample migration files"""
    migrations_dir = temp_dir / "migrations" / "versions"
    migrations_dir.mkdir(parents=True)

    # Create sample migration file
    migration_file = migrations_dir / "001_initial_migration.py"
    migration_file.write_text(
        """
\"\"\"initial migration

Revision ID: 001
Revises: 
Create Date: 2024-01-01 00:00:00.000000

\"\"\"
from alembic import op
import sqlalchemy as sa

revision = '001'
down_revision = None

def upgrade():
    op.create_table('users', 
        sa.Column('id', sa.Integer, primary_key=True),
        sa.Column('email', sa.String(255), nullable=False),
        sa.Column('created_at', sa.DateTime, nullable=False)
    )

def downgrade():
    op.drop_table('users')
"""
    )

    return migrations_dir


@pytest.fixture
def mock_alembic_ini(temp_dir):
    """Create mock alembic.ini file"""
    alembic_ini = temp_dir / "alembic.ini"
    alembic_ini.write_text(
        """
[alembic]
script_location = migrations
sqlalchemy.url = postgresql://test_user:test_password@localhost:5432/test_database

[loggers]
keys = root,sqlalchemy,alembic

[handlers]
keys = console

[formatters]
keys = generic

[logger_root]
level = WARN
handlers = console
qualname =

[logger_sqlalchemy]
level = WARN
handlers =
qualname = sqlalchemy.engine

[logger_alembic]
level = INFO
handlers =
qualname = alembic

[handler_console]
class = StreamHandler
args = (sys.stderr,)
level = NOTSET
formatter = generic

[formatter_generic]
format = %(levelname)-5.5s [%(name)s] %(message)s
datefmt = %H:%M:%S
"""
    )
    return alembic_ini


@pytest.fixture
def test_database_url(test_env):
    """Test database URL"""
    return f"postgresql://{test_env['DB_USER']}:{test_env['DB_PASSWORD']}@{test_env['DB_HOST']}:{test_env['DB_PORT']}/{test_env['DB_NAME']}"


@pytest.fixture
def test_engine(test_database_url):
    """Test database engine"""
    try:
        engine = create_engine(test_database_url)
        yield engine
        engine.dispose()
    except Exception as e:
        pytest.skip(f"Cannot connect to test database: {e}")


@pytest.fixture
def test_session(test_engine):
    """Test database session"""
    TestingSessionLocal = sessionmaker(bind=test_engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()


@pytest.fixture(autouse=True)
def setup_test_logging():
    """Automatically setup test logging"""
    os.environ['LOG_LEVEL'] = 'DEBUG'
    os.environ['LOG_PRETTY_PRINT'] = 'true'
