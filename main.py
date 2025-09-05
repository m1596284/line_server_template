# 1. Python standard library
import os
import time
from contextlib import asynccontextmanager

# 2. Third-party libraries
import psycopg2
import uvicorn
from fastapi import FastAPI
from psycopg2 import OperationalError

# 3. Local application - infrastructure and configuration
from api.v1.api import api_router
from config.settings import Settings
from infrastructure.database import MigrationManager
from infrastructure.database.base import Base, engine
from infrastructure.logger import AppLogger
from shared.middleware import LoggingMiddleware

# Create application logger
AppLogger.initialize_with_file("line_server")
app_logger = AppLogger.create_logger("main")

settings = Settings()


def wait_for_db(max_retries=30, delay=1):
    """Wait for database to be ready"""
    for i in range(max_retries):
        try:
            # Use your settings
            conn = psycopg2.connect(host=settings.db_host, port=settings.db_port, user=settings.db_user, password=settings.db_password, database=settings.db_name)
            conn.close()
            app_logger.info("Database connection successful!")
            return True
        except OperationalError:
            app_logger.info(f"Waiting for database to start... ({i+1}/{max_retries})")
            time.sleep(delay)
    return False


# Database initialization
def initialize_database():
    if not wait_for_db():
        raise Exception("Database connection timeout")
    """Initialize database"""
    try:
        # If auto migration is enabled
        if os.getenv("ALEMBIC_AUTO_MIGRATE", "false").lower() == "true":
            app_logger.info("Executing automatic database migration...")
            migration_manager = MigrationManager()

            # Execute migration
            if migration_manager.upgrade():
                app_logger.info("Database migration completed")
            else:
                app_logger.error("Database migration failed")
                raise Exception("Database migration failed")
        else:
            # Traditional method: directly create tables (for development)
            Base.metadata.create_all(bind=engine)
            app_logger.info("Database table initialization completed")

    except Exception as e:
        app_logger.error(f"Database initialization failed: {e}")
        raise


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan event handler"""
    # Startup
    app_logger.info("Application starting up...")
    initialize_database()
    yield
    # Shutdown (optional cleanup)
    app_logger.info("Application shutting down...")


app = FastAPI(title="Line Server API", description="A FastAPI server following domain-driven design", version="1.0.0", lifespan=lifespan)

# Add logging middleware
app.add_middleware(LoggingMiddleware)
app.include_router(api_router, prefix="/api/v1")


@app.get("/")
def read_root():
    app_logger.info("Root path accessed")
    return {"message": "Welcome to Line Server API, please refer to the /docs for more information."}


@app.get("/health")
def health_check():
    app_logger.debug("Health check called")
    return {"status": "healthy"}


if __name__ == "__main__":
    app_logger.info(f"Starting server, host: {settings.server_host}, port: {settings.server_port}")
    uvicorn.run("main:app", host=settings.server_host, port=settings.server_port, reload=True)
