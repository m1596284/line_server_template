#!/usr/bin/env python3
"""
Test script for logger functionality
"""
import sys
import os

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from infrastructure.logger import AppLogger, LogLevel


def test_basic_functionality():
    """Test basic logger functionality"""
    print("Testing basic logger functionality...")

    # Test console-only initialization
    AppLogger.initialize_console_only("test_app", LogLevel.debug)

    # Test logger creation
    logger = AppLogger.create_logger("test_module")

    # Test logging at different levels
    logger.debug("This is a debug message")
    logger.info("This is an info message")
    logger.warning("This is a warning message")
    logger.error("This is an error message")
    logger.critical("This is a critical message")

    # Test trace ID functionality
    AppLogger.set_trace_id("test-trace-123")
    logger.info("Message with custom trace ID")

    print("Basic functionality test completed.")


def test_file_logging():
    """Test file logging functionality"""
    print("Testing file logging functionality...")

    # Reset logger for file test using the proper reset method
    AppLogger.reset()

    # Initialize with file logging
    AppLogger.initialize_with_file("test_file_app", enable_console=True, enable_file=True)

    # Create logger and test
    logger = AppLogger.create_logger("file_test_module")

    logger.info("Testing file logging")
    logger.error("Testing error file logging")

    # Check if log files were created
    logs_dir = AppLogger.get_logs_directory()
    print(f"Logs directory: {logs_dir}")

    if logs_dir.exists():
        for log_file in logs_dir.glob("*.log*"):
            print(f"Log file created: {log_file}")

    print("File logging test completed.")


def test_environment_variables():
    """Test environment variable configuration"""
    print("Testing environment variable configuration...")

    # Test log level from environment
    os.environ['LOG_LEVEL'] = 'WARNING'
    os.environ['LOG_CONSOLE_PRETTY_PRINT'] = 'true'
    os.environ['LOG_FILE_PRETTY_PRINT'] = 'false'

    # Reset logger using the proper reset method
    AppLogger.reset()

    # Initialize and test
    AppLogger.initialize_console_only("env_test_app")
    logger = AppLogger.create_logger("env_test_module")

    logger.debug("This debug message should not appear (log level is WARNING)")
    logger.warning("This warning message should appear")

    print("Environment variables test completed.")


if __name__ == "__main__":
    try:
        test_basic_functionality()
        print("\n" + "=" * 50 + "\n")

        test_file_logging()
        print("\n" + "=" * 50 + "\n")

        test_environment_variables()

        print("\nAll tests completed successfully!")

    except Exception as e:
        print(f"Test failed with error: {e}")
        import traceback

        traceback.print_exc()
