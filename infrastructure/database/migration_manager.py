import os
import subprocess
from pathlib import Path
from infrastructure.logger import AppLogger


class MigrationManager:
    """Database migration management tool"""

    def __init__(self):
        self.logger = AppLogger.create_logger("migration_manager")
        self.project_root = Path(__file__).parent.parent.parent
        self.alembic_ini = self.project_root / "infrastructure/database/migrations/alembic.ini"

    def create_migration(self, message: str, auto_generate: bool = True):
        """Create new migration"""
        try:
            cmd = ["alembic", "-c", str(self.alembic_ini)]

            if auto_generate:
                cmd.extend(["revision", "--autogenerate", "-m", message])
            else:
                cmd.extend(["revision", "-m", message])

            result = subprocess.run(cmd, capture_output=True, text=True, cwd=self.project_root)

            if result.returncode == 0:
                self.logger.info(f"Migration created successfully: {message}")
                return True
            else:
                self.logger.error(f"Migration creation failed: {result.stderr}")
                return False

        except Exception as e:
            self.logger.error(f"Error creating migration: {e}")
            return False

    def upgrade(self, revision: str = "head"):
        """Execute migration upgrade"""
        try:
            cmd = ["alembic", "-c", str(self.alembic_ini), "upgrade", revision]
            result = subprocess.run(cmd, capture_output=True, text=True, cwd=self.project_root)

            if result.returncode == 0:
                self.logger.info(f"Migration upgraded successfully to version: {revision}")
                return True
            else:
                self.logger.error(f"Migration upgrade failed: {result.stderr}")
                return False

        except Exception as e:
            self.logger.error(f"Error during migration upgrade: {e}")
            return False

    def downgrade(self, revision: str):
        """Execute migration downgrade"""
        try:
            cmd = ["alembic", "-c", str(self.alembic_ini), "downgrade", revision]
            result = subprocess.run(cmd, capture_output=True, text=True, cwd=self.project_root)

            if result.returncode == 0:
                self.logger.info(f"Migration downgraded successfully to version: {revision}")
                return True
            else:
                self.logger.error(f"Migration downgrade failed: {result.stderr}")
                return False

        except Exception as e:
            self.logger.error(f"Error during migration downgrade: {e}")
            return False

    def current_version(self):
        """Get current migration version"""
        try:
            cmd = ["alembic", "-c", str(self.alembic_ini), "current"]
            result = subprocess.run(cmd, capture_output=True, text=True, cwd=self.project_root)

            if result.returncode == 0:
                return result.stdout.strip()
            else:
                self.logger.error(f"Failed to get current version: {result.stderr}")
                return None

        except Exception as e:
            self.logger.error(f"Error getting current version: {e}")
            return None

    def history(self):
        """Get migration history"""
        try:
            cmd = ["alembic", "-c", str(self.alembic_ini), "history"]
            result = subprocess.run(cmd, capture_output=True, text=True, cwd=self.project_root)

            if result.returncode == 0:
                return result.stdout
            else:
                self.logger.error(f"Failed to get migration history: {result.stderr}")
                return None

        except Exception as e:
            self.logger.error(f"Error getting migration history: {e}")
            return None
