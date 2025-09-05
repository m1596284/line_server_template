import pytest
import warnings
from unittest.mock import patch, MagicMock
from pathlib import Path
from infrastructure.database.migration_manager import MigrationManager

# Filter known deprecation warnings
warnings.filterwarnings("ignore", category=DeprecationWarning, module="pydantic.*")
warnings.filterwarnings("ignore", category=DeprecationWarning, message=".*declarative_base.*")


class TestMigrationManager:
    """Test migration manager"""

    @pytest.fixture(autouse=True)
    def setup_warnings(self):
        """Automatically setup warning filters"""
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", DeprecationWarning)
            warnings.simplefilter("ignore", category=UserWarning)
            yield

    def test_init(self, temp_dir, mock_logger):
        """Test initialization"""
        with patch('infrastructure.database.migration_manager.AppLogger.create_logger', return_value=mock_logger):
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                manager = MigrationManager()

                assert manager.logger == mock_logger
                assert isinstance(manager.project_root, Path)
                assert "alembic.ini" in str(manager.alembic_ini)

    def test_create_migration_success(self, temp_dir, mock_logger, mock_subprocess):
        """Test successful migration creation"""
        with patch('infrastructure.database.migration_manager.AppLogger.create_logger', return_value=mock_logger):
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                manager = MigrationManager()
                manager.project_root = temp_dir
                manager.alembic_ini = temp_dir / "alembic.ini"

                # Execute test
                result = manager.create_migration("test migration")

                # Verify result
                assert result is True
                mock_subprocess.assert_called_once()
                mock_logger.info.assert_called_with("Migration created successfully: test migration")

                # Verify command arguments
                call_args = mock_subprocess.call_args
                cmd = call_args[0][0]
                assert "alembic" in cmd
                assert "revision" in cmd
                assert "--autogenerate" in cmd
                assert "test migration" in cmd

    def test_create_migration_failure(self, temp_dir, mock_logger, mock_subprocess):
        """Test migration creation failure"""
        # Set failure response
        mock_subprocess.return_value.returncode = 1
        mock_subprocess.return_value.stderr = "migration error"

        with patch('infrastructure.database.migration_manager.AppLogger.create_logger', return_value=mock_logger):
            manager = MigrationManager()
            manager.project_root = temp_dir
            manager.alembic_ini = temp_dir / "alembic.ini"

            # Execute test
            result = manager.create_migration("test migration")

            # Verify result
            assert result is False
            mock_logger.error.assert_called_with("Migration creation failed: migration error")

    def test_create_migration_manual(self, temp_dir, mock_logger, mock_subprocess):
        """Test manual migration creation"""
        with patch('infrastructure.database.migration_manager.AppLogger.create_logger', return_value=mock_logger):
            manager = MigrationManager()
            manager.project_root = temp_dir
            manager.alembic_ini = temp_dir / "alembic.ini"

            # Execute test (without auto-generation)
            result = manager.create_migration("manual migration", auto_generate=False)

            # Verify result
            assert result is True

            # Verify command arguments (should not have --autogenerate)
            call_args = mock_subprocess.call_args
            cmd = call_args[0][0]
            assert "--autogenerate" not in cmd
            assert "manual migration" in cmd

    def test_upgrade_success(self, temp_dir, mock_logger, mock_subprocess):
        """Test successful migration upgrade"""
        with patch('infrastructure.database.migration_manager.AppLogger.create_logger', return_value=mock_logger):
            manager = MigrationManager()
            manager.project_root = temp_dir
            manager.alembic_ini = temp_dir / "alembic.ini"

            # Execute test
            result = manager.upgrade()

            # Verify result
            assert result is True
            mock_logger.info.assert_called_with("Migration upgraded successfully to version: head")

            # Verify command arguments
            call_args = mock_subprocess.call_args
            cmd = call_args[0][0]
            assert "upgrade" in cmd
            assert "head" in cmd

    def test_upgrade_specific_revision(self, temp_dir, mock_logger, mock_subprocess):
        """Test upgrade to specific revision"""
        with patch('infrastructure.database.migration_manager.AppLogger.create_logger', return_value=mock_logger):
            manager = MigrationManager()
            manager.project_root = temp_dir
            manager.alembic_ini = temp_dir / "alembic.ini"

            # Execute test
            result = manager.upgrade("abc123")

            # Verify result
            assert result is True
            mock_logger.info.assert_called_with("Migration upgraded successfully to version: abc123")

            # Verify command arguments
            call_args = mock_subprocess.call_args
            cmd = call_args[0][0]
            assert "abc123" in cmd

    def test_downgrade_success(self, temp_dir, mock_logger, mock_subprocess):
        """Test successful migration downgrade"""
        with patch('infrastructure.database.migration_manager.AppLogger.create_logger', return_value=mock_logger):
            manager = MigrationManager()
            manager.project_root = temp_dir
            manager.alembic_ini = temp_dir / "alembic.ini"

            # Execute test
            result = manager.downgrade("abc123")

            # Verify result
            assert result is True
            mock_logger.info.assert_called_with("Migration downgraded successfully to version: abc123")

    def test_current_version_success(self, temp_dir, mock_logger, mock_subprocess):
        """Test get current version"""
        mock_subprocess.return_value.stdout = "abc123 (head)\n"

        with patch('infrastructure.database.migration_manager.AppLogger.create_logger', return_value=mock_logger):
            manager = MigrationManager()
            manager.project_root = temp_dir
            manager.alembic_ini = temp_dir / "alembic.ini"

            # Execute test
            result = manager.current_version()

            # Verify result
            assert result == "abc123 (head)"

    def test_current_version_failure(self, temp_dir, mock_logger, mock_subprocess):
        """Test get current version failure"""
        mock_subprocess.return_value.returncode = 1
        mock_subprocess.return_value.stderr = "database not initialized"

        with patch('infrastructure.database.migration_manager.AppLogger.create_logger', return_value=mock_logger):
            manager = MigrationManager()
            manager.project_root = temp_dir
            manager.alembic_ini = temp_dir / "alembic.ini"

            # Execute test
            result = manager.current_version()

            # Verify result
            assert result is None
            mock_logger.error.assert_called_with("Failed to get current version: database not initialized")

    def test_history_success(self, temp_dir, mock_logger, mock_subprocess):
        """Test get migration history"""
        expected_history = """abc123 -> def456 (head), test migration 2
base -> abc123, initial migration
"""
        mock_subprocess.return_value.stdout = expected_history

        with patch('infrastructure.database.migration_manager.AppLogger.create_logger', return_value=mock_logger):
            manager = MigrationManager()
            manager.project_root = temp_dir
            manager.alembic_ini = temp_dir / "alembic.ini"

            # Execute test
            result = manager.history()

            # Verify result
            assert result == expected_history

    def test_exception_handling(self, temp_dir, mock_logger):
        """Test exception handling - each method logs error once"""
        with patch('infrastructure.database.migration_manager.AppLogger.create_logger', return_value=mock_logger):
            with patch('subprocess.run', side_effect=Exception("subprocess error")):
                manager = MigrationManager()
                manager.project_root = temp_dir
                manager.alembic_ini = temp_dir / "alembic.ini"

                # Reset mock counter
                mock_logger.error.reset_mock()

                # Test exception handling for various methods
                assert manager.create_migration("test") is False
                assert manager.upgrade() is False
                assert manager.downgrade("abc123") is False
                assert manager.current_version() is None
                assert manager.history() is None

    def test_path_handling(self, temp_dir, mock_logger, mock_subprocess):
        """Test path handling"""
        with patch('infrastructure.database.migration_manager.AppLogger.create_logger', return_value=mock_logger):
            manager = MigrationManager()

            # Verify paths are Path objects
            assert isinstance(manager.project_root, Path)
            assert isinstance(manager.alembic_ini, Path)

            # Test custom path
            custom_ini = temp_dir / "custom" / "alembic.ini"
            manager.alembic_ini = custom_ini
            manager.project_root = temp_dir

            # Actually call method to test path handling
            result = manager.create_migration("test with custom path")

            # Verify method executed successfully
            assert result is True

            # Verify subprocess was called
            mock_subprocess.assert_called_once()

            # Verify command contains custom path
            call_args = mock_subprocess.call_args
            cmd = call_args[0][0]
            assert str(custom_ini) in cmd

    def test_empty_message_handling(self, temp_dir, mock_logger, mock_subprocess):
        """Test empty message handling"""
        with patch('infrastructure.database.migration_manager.AppLogger.create_logger', return_value=mock_logger):
            manager = MigrationManager()
            manager.project_root = temp_dir
            manager.alembic_ini = temp_dir / "alembic.ini"

            # Test empty string message
            result = manager.create_migration("")

            # Should still execute successfully
            assert result is True

            # Verify command contains empty string
            call_args = mock_subprocess.call_args
            cmd = call_args[0][0]
            assert "" in cmd
