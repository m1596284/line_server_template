"""
Database base model configuration
Using SQLAlchemy 2.0+ new API
"""

# 1. Python standard library
import os
import warnings
from datetime import datetime
from typing import Optional

# 2. Third-party libraries
from dotenv import load_dotenv
from sqlalchemy import DateTime, Integer, create_engine, func
from sqlalchemy.ext.declarative import declarative_base as _legacy_declarative_base
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

# Load environment variables
load_dotenv()


class Base(DeclarativeBase):
    """
    Base class for all models
    Using SQLAlchemy 2.0+ DeclarativeBase
    """

    pass


class TimestampMixin:
    """Timestamp mixin class"""

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), onupdate=func.now(), nullable=True)


class BaseModel(Base, TimestampMixin):
    """
    Base model with ID and timestamps
    """

    __abstract__ = True

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)


# Database connection configuration
def get_database_url():
    """Get database connection URL"""
    db_user = os.getenv("DB_USER")
    db_password = os.getenv("DB_PASSWORD")
    db_host = os.getenv("DB_HOST")
    db_port = os.getenv("DB_PORT")
    db_name = os.getenv("DB_NAME")

    # Use test database for test environment
    if os.getenv("TESTING"):
        db_name = os.getenv("TEST_DB_NAME", "ma_server_test_db")

    return f"postgresql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"


# Create database engine
DATABASE_URL = get_database_url()

try:
    engine = create_engine(
        DATABASE_URL,
        echo=os.getenv("SQL_ECHO", "false").lower() == "true",
        pool_pre_ping=True,
        pool_recycle=300,
        # Remove future=True as it's default in SQLAlchemy 2.0+
    )
except Exception as e:
    # If unable to connect to database (e.g. in test or development environment), create a mock engine
    warnings.warn(f"Unable to connect to database: {e}, using SQLite memory engine", UserWarning)

    # Create a basic engine for testing
    engine = create_engine("sqlite:///:memory:", echo=False)

# Create Session factory
SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
    # Remove future=True as it's default in SQLAlchemy 2.0+
)


def get_db():
    """Get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Backward compatibility - if other places still use old import method


def get_legacy_base():
    """Provide backward compatible declarative_base, but with warning"""
    warnings.warn("Using legacy declarative_base is deprecated, please use new Base class", DeprecationWarning, stacklevel=2)
    return _legacy_declarative_base()


# If backward compatibility is needed
# LegacyBase = get_legacy_base()


# Function to initialize database tables
def create_tables():
    """Create all tables"""
    Base.metadata.create_all(bind=engine)


def drop_tables():
    """Drop all tables"""
    Base.metadata.drop_all(bind=engine)


def reset_database():
    """Reset database (drop and recreate all tables)"""
    drop_tables()
    create_tables()


# Test helper function
def get_test_db():
    """Get test database session"""
    if not os.getenv("TESTING"):
        raise RuntimeError("Can only use test database in test environment")

    # Create independent session for testing
    test_engine = create_engine("sqlite:///:memory:", echo=False)

    # Create tables
    Base.metadata.create_all(bind=test_engine)

    TestSessionLocal = sessionmaker(bind=test_engine, autocommit=False, autoflush=False)

    session = TestSessionLocal()
    try:
        yield session
    finally:
        session.close()


# Export main components
__all__ = ["Base", "BaseModel", "TimestampMixin", "engine", "SessionLocal", "get_db", "get_database_url", "create_tables", "drop_tables", "reset_database", "get_test_db"]
