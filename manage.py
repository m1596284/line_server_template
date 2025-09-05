#!/usr/bin/env python3
"""
Database management command tool

Usage:
    python manage.py migrate                    # Execute migration to latest version
    python manage.py migrate --to <revision>    # Migrate to specified version
    python manage.py makemigrations <message>   # Create new migration
    python manage.py makemigrations <message> --manual  # Manually create empty migration
    python manage.py current                    # View current version
    python manage.py history                    # View migration history
    python manage.py downgrade <revision>       # Downgrade to specified version
    python manage.py show <revision>            # Display specific migration content
    python manage.py heads                      # Display all head versions
    python manage.py merge <message>            # Merge multiple heads

Examples:
    python manage.py makemigrations "Add user phone field"
    python manage.py migrate
    python manage.py current
    python manage.py downgrade -1
"""

# 1. Python standard library
import argparse
import os
import subprocess
import sys
from pathlib import Path

# Ensure project modules can be imported
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# 3. Local application - infrastructure and configuration
try:
    from infrastructure.database.migration_manager import MigrationManager
    from infrastructure.logger import AppLogger
except ImportError as e:
    print(f"Error: Cannot import required modules: {e}")
    print("Please ensure you are running this script in the correct directory")
    sys.exit(1)


def setup_logging():
    """Setup logging"""
    try:
        AppLogger.initialize_console_only("manage")
        return AppLogger.create_logger("manage")
    except Exception as e:
        print(f"Warning: Cannot initialize logging system: {e}")
        return None


def handle_migrate(args, manager, logger):
    """Handle migrate command"""
    target = args.to if hasattr(args, 'to') else 'head'

    if logger:
        logger.info(f"Starting migration to version: {target}")
    else:
        print(f"Starting migration to version: {target}")

    try:
        success = manager.upgrade(target)

        if success:
            message = f"✅ Migration completed successfully to version: {target}"
        else:
            message = f"❌ Migration failed: {target}"
    except Exception as e:
        error_str = str(e)
        if "already exists" in error_str:
            message = "⚠️  Table already exists, please use 'python manage.py reset_migration' to reset migration state"
            if logger:
                logger.warning(message)
            else:
                print(message)
            return False
        else:
            message = f"❌ Error occurred during migration: {e}"
            success = False

    if logger:
        logger.info(message) if success else logger.error(message)
    else:
        print(message)

    return success


def handle_reset_migration(args, manager, logger):
    """Handle reset_migration command"""
    try:
        log_msg = "🔄 Starting to reset migration state..."
        if logger:
            logger.info(log_msg)
        else:
            print(log_msg)

        project_root = Path(__file__).parent
        alembic_ini = project_root / "infrastructure/database/migrations/alembic.ini"

        # Method 1: First try to get current state
        current_cmd = ["alembic", "-c", str(alembic_ini), "current"]
        current_result = subprocess.run(current_cmd, capture_output=True, text=True, cwd=project_root)

        print(f"Current state check: {current_result.stdout.strip() if current_result.stdout else 'No version record'}")

        # Method 2: Get latest migration version
        heads_cmd = ["alembic", "-c", str(alembic_ini), "heads"]
        heads_result = subprocess.run(heads_cmd, capture_output=True, text=True, cwd=project_root)

        if heads_result.returncode == 0 and heads_result.stdout.strip():
            # Extract version number (usually in first line)
            head_version = heads_result.stdout.strip().split('\n')[0].split()[0]
            print(f"Found latest version: {head_version}")

            # Method 3: Mark current state as latest migration
            stamp_cmd = ["alembic", "-c", str(alembic_ini), "stamp", head_version]
            stamp_result = subprocess.run(stamp_cmd, capture_output=True, text=True, cwd=project_root)

            if stamp_result.returncode == 0:
                success_msg = f"✅ Database marked as version: {head_version}"
                if logger:
                    logger.info(success_msg)
                else:
                    print(success_msg)

                print("\n🎉 Migration state reset successful!")
                print("💡 You can now run 'python manage.py migrate' normally")
                return True
            else:
                # If stamp fails, might need to create alembic_version table first
                print("⚠️  stamp command failed, attempting force reset...")

                # Method 4: Use stamp command with --purge option (if supported)
                purge_cmd = ["alembic", "-c", str(alembic_ini), "stamp", "--purge", head_version]
                purge_result = subprocess.run(purge_cmd, capture_output=True, text=True, cwd=project_root)

                if purge_result.returncode == 0:
                    print(f"✅ Force reset successful: {head_version}")
                    return True
                else:
                    error_msg = f"❌ Reset failed: {stamp_result.stderr}"
                    if logger:
                        logger.error(error_msg)
                    else:
                        print(error_msg)
                        print(f"Purge error: {purge_result.stderr}")
                    return False
        else:
            error_msg = f"❌ Cannot get heads: {heads_result.stderr}"
            if logger:
                logger.error(error_msg)
            else:
                print(error_msg)
            return False

    except Exception as e:
        error_msg = f"❌ Error occurred while resetting migration state: {e}"
        if logger:
            logger.error(error_msg)
        else:
            print(error_msg)
        return False


def handle_makemigrations(args, manager, logger):
    """Handle makemigrations command"""
    message = args.message
    auto_generate = not getattr(args, 'manual', False)

    log_msg = f"Creating {'auto-generated' if auto_generate else 'manual'} migration: {message}"
    if logger:
        logger.info(log_msg)
    else:
        print(log_msg)

    success = manager.create_migration(message, auto_generate)

    result_msg = f"✅ Migration file created successfully: {message}" if success else "❌ Migration file creation failed"

    if logger:
        logger.info(result_msg) if success else logger.error(result_msg)
    else:
        print(result_msg)

    return success


def handle_current(args, manager, logger):
    """Handle current command"""
    try:
        version = manager.current_version()

        # Parse the version output to extract only the version number
        if version:
            # Remove any database URL lines and extract only the version info
            lines = version.split('\n')
            version_line = None

            for line in lines:
                line = line.strip()
                # Skip database URL lines and empty lines
                if line and not line.startswith('postgresql://') and not line.startswith('Using database URL:'):
                    version_line = line
                    break

            if version_line:
                message = f"📍 Current database version: {version_line}"
                if logger:
                    logger.info(message)
                else:
                    print(message)
                return True
            else:
                message = "📍 Database not yet migrated (no version record)"
                if logger:
                    logger.info(message)
                else:
                    print(message)
                return True
        else:
            # If no version returned, try using alembic command directly
            import subprocess
            from pathlib import Path

            project_root = Path(__file__).parent
            alembic_ini = project_root / "infrastructure/database/migrations/alembic.ini"

            cmd = ["alembic", "-c", str(alembic_ini), "current"]
            result = subprocess.run(cmd, capture_output=True, text=True, cwd=project_root)

            if result.returncode == 0:
                current_version = result.stdout.strip()
                if current_version:
                    # Parse the output to get only the version number
                    lines = current_version.split('\n')
                    version_line = None

                    for line in lines:
                        line = line.strip()
                        # Skip database URL lines and empty lines
                        if line and not line.startswith('postgresql://') and not line.startswith('Using database URL:'):
                            version_line = line
                            break

                    if version_line:
                        message = f"📍 Current database version: {version_line}"
                    else:
                        message = "📍 Database not yet migrated (no version record)"

                    if logger:
                        logger.info(message)
                    else:
                        print(message)
                    return True
                else:
                    message = "📍 Database not yet migrated (no version record)"
                    if logger:
                        logger.info(message)
                    else:
                        print(message)
                    return True
            else:
                message = f"❌ Cannot get current version: {result.stderr.strip() if result.stderr else 'Unknown error'}"
                if logger:
                    logger.error(message)
                else:
                    print(message)
                return False

    except Exception as e:
        message = f"❌ Error occurred while getting current version: {e}"
        if logger:
            logger.error(message)
        else:
            print(message)
        return False


def handle_history(args, manager, logger):
    """Handle history command"""
    history = manager.history()

    if history:
        print("📚 Migration history:")
        print("-" * 50)
        print(history)
        return True
    else:
        message = "❌ Cannot get migration history"
        if logger:
            logger.error(message)
        else:
            print(message)
        return False


def handle_downgrade(args, manager, logger):
    """Handle downgrade command"""
    revision = args.revision

    log_msg = f"Starting downgrade to version: {revision}"
    if logger:
        logger.info(log_msg)
    else:
        print(log_msg)

    success = manager.downgrade(revision)

    result_msg = f"✅ Downgrade successful to version: {revision}" if success else "❌ Downgrade failed"

    if logger:
        logger.info(result_msg) if success else logger.error(result_msg)
    else:
        print(result_msg)

    return success


def handle_show(args, manager, logger):
    """Handle show command"""
    revision = args.revision

    try:
        import subprocess
        from pathlib import Path

        project_root = Path(__file__).parent
        alembic_ini = project_root / "infrastructure/database/migrations/alembic.ini"

        cmd = ["alembic", "-c", str(alembic_ini), "show", revision]
        result = subprocess.run(cmd, capture_output=True, text=True, cwd=project_root)

        if result.returncode == 0:
            print(f"📄 Migration {revision} details:")
            print("-" * 50)
            print(result.stdout)
            return True
        else:
            message = f"❌ Cannot display migration {revision}: {result.stderr}"
            if logger:
                logger.error(message)
            else:
                print(message)
            return False

    except Exception as e:
        message = f"❌ Error occurred while displaying migration: {e}"
        if logger:
            logger.error(message)
        else:
            print(message)
        return False


def handle_heads(args, manager, logger):
    """Handle heads command"""
    try:
        import subprocess
        from pathlib import Path

        project_root = Path(__file__).parent
        alembic_ini = project_root / "infrastructure/database/migrations/alembic.ini"

        cmd = ["alembic", "-c", str(alembic_ini), "heads"]
        result = subprocess.run(cmd, capture_output=True, text=True, cwd=project_root)

        if result.returncode == 0:
            print("🔝 Current Head versions:")
            print("-" * 30)
            print(result.stdout)
            return True
        else:
            message = f"❌ Cannot get heads: {result.stderr}"
            if logger:
                logger.error(message)
            else:
                print(message)
            return False

    except Exception as e:
        message = f"❌ Error occurred while getting heads: {e}"
        if logger:
            logger.error(message)
        else:
            print(message)
        return False


def handle_merge(args, manager, logger):
    """Handle merge command"""
    message = args.message

    try:
        import subprocess
        from pathlib import Path

        project_root = Path(__file__).parent
        alembic_ini = project_root / "infrastructure/database/migrations/alembic.ini"

        cmd = ["alembic", "-c", str(alembic_ini), "merge", "heads", "-m", message]
        result = subprocess.run(cmd, capture_output=True, text=True, cwd=project_root)

        if result.returncode == 0:
            success_msg = f"✅ Merge completed: {message}"
            if logger:
                logger.info(success_msg)
            else:
                print(success_msg)
            return True
        else:
            error_msg = f"❌ Merge failed: {result.stderr}"
            if logger:
                logger.error(error_msg)
            else:
                print(error_msg)
            return False

    except Exception as e:
        error_msg = f"❌ Error occurred during merge: {e}"
        if logger:
            logger.error(error_msg)
        else:
            print(error_msg)
        return False


def create_parser():
    """Create command line parser"""
    parser = argparse.ArgumentParser(description='MA Server Database Management Tool', formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)

    subparsers = parser.add_subparsers(dest='command', help='Available commands')

    # migrate command
    migrate_parser = subparsers.add_parser('migrate', help='Execute database migration')
    migrate_parser.add_argument('--to', default='head', help='Migrate to specified version (default: head)')

    # makemigrations command
    makemigrations_parser = subparsers.add_parser('makemigrations', help='Create new migration')
    makemigrations_parser.add_argument('message', help='Migration description message')
    makemigrations_parser.add_argument('--manual', action='store_true', help='Manually create migration (do not auto-generate changes)')

    # current command
    subparsers.add_parser('current', help='Display current migration version')

    # history command
    subparsers.add_parser('history', help='Display migration history')

    # downgrade command
    downgrade_parser = subparsers.add_parser('downgrade', help='Downgrade database to specified version')
    downgrade_parser.add_argument('revision', help='Target version (use -1 for previous version)')

    # show command
    show_parser = subparsers.add_parser('show', help='Display detailed information of specific migration')
    show_parser.add_argument('revision', help='Migration version to display')

    # heads command
    subparsers.add_parser('heads', help='Display all head versions')

    # merge command
    merge_parser = subparsers.add_parser('merge', help='Merge multiple head versions')
    merge_parser.add_argument('message', help='Merge description message')

    # reset_migration command
    subparsers.add_parser('reset_migration', help='Reset migration state (solve table already exists problem)')

    return parser


def main():
    """Main function"""
    parser = create_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        return

    # Setup logging
    logger = setup_logging()

    # Create migration manager
    try:
        manager = MigrationManager()
    except Exception as e:
        error_msg = f"❌ Cannot initialize migration manager: {e}"
        if logger:
            logger.error(error_msg)
        else:
            print(error_msg)
        sys.exit(1)

    # Command handler mapping
    command_handlers = {
        'migrate': handle_migrate,
        'makemigrations': handle_makemigrations,
        'current': handle_current,
        'history': handle_history,
        'downgrade': handle_downgrade,
        'show': handle_show,
        'heads': handle_heads,
        'merge': handle_merge,
        'reset_migration': handle_reset_migration,
    }

    # Execute corresponding command handler
    handler = command_handlers.get(args.command)
    if handler:
        try:
            success = handler(args, manager, logger)
            sys.exit(0 if success else 1)
        except Exception as e:
            error_msg = f"❌ Unexpected error occurred while executing command: {e}"
            if logger:
                logger.error(error_msg)
            else:
                print(error_msg)
            sys.exit(1)
    else:
        print(f"❌ Unknown command: {args.command}")
        parser.print_help()
        sys.exit(1)


if __name__ == '__main__':
    main()
