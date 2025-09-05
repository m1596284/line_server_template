# 1. Python standard library
import json
import logging
import os
import sys
import threading
import uuid
from datetime import datetime
from enum import IntEnum
from logging.handlers import RotatingFileHandler
from pathlib import Path

# 2. Third-party libraries
from pythonjsonlogger import json as jsonlogger
from dotenv import load_dotenv

load_dotenv(dotenv_path="../.env", override=True)


class LogLevel(IntEnum):
    debug = 10
    info = 20
    warning = 30
    error = 40
    critical = 50
    none = 0

    @classmethod
    def has_value(cls, value):
        return value in cls._value2member_map_


class TraceIdFilter(logging.Filter):
    _thread_local = threading.local()

    @classmethod
    def set_trace_id(cls, trace_id):
        cls._thread_local.trace_id = trace_id

    @classmethod
    def get_trace_id(cls):
        if not hasattr(cls._thread_local, 'trace_id'):
            cls._thread_local.trace_id = str(uuid.uuid4())
        return cls._thread_local.trace_id

    def filter(self, record):
        if not hasattr(record, 'trace_id'):
            record.trace_id = self.get_trace_id()
        return True


class CustomJsonFormatter(jsonlogger.JsonFormatter):
    def __init__(self, *args, **kwargs):
        self.pretty_print = kwargs.pop('pretty_print', False)
        super().__init__(*args, **kwargs)

    def format(self, record):
        log_record = {}
        dt = datetime.fromtimestamp(record.created)
        log_record['timestamp'] = dt.strftime('%Y-%m-%d,%H:%M:%S.%f')[:-3]
        log_record['level'] = record.levelname
        log_record['file_name'] = record.filename
        log_record['func_name'] = record.funcName
        log_record['line_number'] = record.lineno
        log_record['logger_name'] = record.name
        log_record['trace_id'] = getattr(record, 'trace_id', '')
        log_record['message'] = record.getMessage()

        if self.pretty_print:
            return json.dumps(log_record, ensure_ascii=False, indent=2, sort_keys=True)
        else:
            return json.dumps(log_record, ensure_ascii=False)


class AppLogger:
    """
    Singleton logger manager for the application.
    Provides centralized logging configuration with console and file outputs.
    """

    default: logging.Logger = None
    console_formatter = None
    file_formatter = None
    _console_handler = None
    _file_handler = None
    _error_file_handler = None
    _default_log_level = LogLevel.none
    _trace_filter = TraceIdFilter()
    _logs_dir = None
    _initialized = False

    @staticmethod
    def _ensure_formatters():
        """Ensure formatters are initialized with environment variables"""
        if AppLogger.console_formatter is None:
            AppLogger.console_formatter = CustomJsonFormatter(pretty_print=os.getenv('LOG_CONSOLE_PRETTY_PRINT', 'false').lower() == 'true')
        if AppLogger.file_formatter is None:
            AppLogger.file_formatter = CustomJsonFormatter(pretty_print=os.getenv('LOG_FILE_PRETTY_PRINT', 'false').lower() == 'true')

    @staticmethod
    def _ensure_logs_directory():
        """Ensure logs directory exists and return its path"""
        if AppLogger._logs_dir is None:
            project_root = Path(__file__).parent.parent
            AppLogger._logs_dir = project_root / "logs"

        AppLogger._logs_dir.mkdir(exist_ok=True)
        return AppLogger._logs_dir

    @staticmethod
    def _is_initialized():
        """Check if logger has been initialized"""
        return AppLogger._initialized and AppLogger.default is not None

    @staticmethod
    def _initialize_default_log_level(loglevel):
        """Initialize default log level, fallback to INFO if none specified"""
        if loglevel == LogLevel.none:
            loglevel = LogLevel.info
        AppLogger._default_log_level = loglevel
        AppLogger.default.setLevel(loglevel)

    @staticmethod
    def initialize_console_only(logger_name, loglevel=LogLevel.none):
        """Initialize logger with console output only"""
        if AppLogger._is_initialized():
            return

        AppLogger.default = logging.getLogger(logger_name)
        AppLogger._console_handler = AppLogger._create_console_handler()
        AppLogger.default.addHandler(AppLogger._console_handler)
        AppLogger._initialize_default_log_level(loglevel)
        AppLogger._initialized = True

    @staticmethod
    def initialize_with_file(logger_name, enable_console=True, enable_file=True, max_file_size_mb=10, backup_count=5, logs_dir=None):
        """
        Initialize logger with file output support

        Args:
            logger_name: Logger name
            enable_console: Enable console output
            enable_file: Enable file output
            max_file_size_mb: Maximum log file size in MB
            backup_count: Number of backup files to keep
            logs_dir: Custom logs directory path
        """
        if AppLogger._is_initialized():
            return

        if logs_dir:
            AppLogger._logs_dir = Path(logs_dir)

        logs_dir = AppLogger._ensure_logs_directory()
        AppLogger.default = logging.getLogger(logger_name)

        # Add console handler
        if enable_console:
            AppLogger._console_handler = AppLogger._create_console_handler()
            AppLogger.default.addHandler(AppLogger._console_handler)

        # Add file handlers
        if enable_file:
            AppLogger._file_handler = AppLogger._create_file_handler(logs_dir / f"{logger_name}.log", max_file_size_mb, backup_count)
            AppLogger.default.addHandler(AppLogger._file_handler)

            AppLogger._error_file_handler = AppLogger._create_error_file_handler(logs_dir / f"{logger_name}_error.log", max_file_size_mb, backup_count)
            AppLogger.default.addHandler(AppLogger._error_file_handler)

        # Set log level from environment or configuration
        AppLogger._set_level_from_config()
        AppLogger._initialized = True

    @staticmethod
    def _set_level_from_config():
        """Set log level from configuration"""
        # Priority: Environment variable > Configuration file > Default value
        log_level_str = os.getenv('LOG_LEVEL', 'INFO').upper()

        level_mapping = {'DEBUG': LogLevel.debug, 'INFO': LogLevel.info, 'WARNING': LogLevel.warning, 'ERROR': LogLevel.error, 'CRITICAL': LogLevel.critical}

        log_level = level_mapping.get(log_level_str, LogLevel.info)
        AppLogger.set_level(log_level)

    @staticmethod
    def set_level(level: LogLevel):
        """Dynamically set log level"""
        if AppLogger.default:
            AppLogger.default.setLevel(level)
        AppLogger._default_log_level = level

    @staticmethod
    def create_logger(name, level=None):
        """Create a new logger with shared handlers"""
        if not AppLogger._is_initialized():
            raise AssertionError("app logger not initialized")

        logger = logging.getLogger(name)
        logger.propagate = False

        # Clear existing handlers to avoid duplicates
        logger.handlers.clear()

        # Add handlers
        if AppLogger._console_handler:
            logger.addHandler(AppLogger._console_handler)
        if AppLogger._file_handler:
            logger.addHandler(AppLogger._file_handler)
        if AppLogger._error_file_handler:
            logger.addHandler(AppLogger._error_file_handler)

        final_level = level if level is not None else AppLogger._default_log_level
        logger.setLevel(final_level)
        return logger

    @staticmethod
    def _create_console_handler():
        """Create console handler with formatter and filter"""
        AppLogger._ensure_formatters()
        console_handler = logging.StreamHandler(stream=sys.stdout)
        console_handler.setFormatter(AppLogger.console_formatter)
        console_handler.addFilter(AppLogger._trace_filter)
        return console_handler

    @staticmethod
    def _create_file_handler(log_file_path, max_file_size_mb, backup_count):
        """Create rotating file handler for general logs"""
        AppLogger._ensure_formatters()
        max_bytes = max_file_size_mb * 1024 * 1024
        file_handler = RotatingFileHandler(log_file_path, maxBytes=max_bytes, backupCount=backup_count, encoding='utf-8')
        file_handler.setFormatter(AppLogger.file_formatter)
        file_handler.addFilter(AppLogger._trace_filter)
        return file_handler

    @staticmethod
    def _create_error_file_handler(log_file_path, max_file_size_mb, backup_count):
        """Create rotating file handler for error logs only (ERROR and CRITICAL)"""
        AppLogger._ensure_formatters()
        max_bytes = max_file_size_mb * 1024 * 1024
        error_handler = RotatingFileHandler(log_file_path, maxBytes=max_bytes, backupCount=backup_count, encoding='utf-8')
        error_handler.setLevel(logging.ERROR)
        error_handler.setFormatter(AppLogger.file_formatter)
        error_handler.addFilter(AppLogger._trace_filter)
        return error_handler

    @staticmethod
    def set_trace_id(trace_id):
        """Set trace ID for current thread"""
        TraceIdFilter.set_trace_id(trace_id)

    @staticmethod
    def get_trace_id():
        """Get trace ID for current thread"""
        return TraceIdFilter.get_trace_id()

    @staticmethod
    def get_logs_directory():
        """Get logs directory path"""
        return AppLogger._logs_dir or AppLogger._ensure_logs_directory()

    @staticmethod
    def reset():
        """Reset logger configuration (useful for testing)"""
        # Close and remove handlers safely
        if AppLogger._console_handler:
            try:
                AppLogger._console_handler.close()
            except Exception:
                pass
        if AppLogger._file_handler:
            try:
                AppLogger._file_handler.close()
            except Exception:
                pass
        if AppLogger._error_file_handler:
            try:
                AppLogger._error_file_handler.close()
            except Exception:
                pass

        # Reset all class variables
        AppLogger.default = None
        AppLogger.console_formatter = None
        AppLogger.file_formatter = None
        AppLogger._console_handler = None
        AppLogger._file_handler = None
        AppLogger._error_file_handler = None
        AppLogger._default_log_level = LogLevel.none
        AppLogger._logs_dir = None
        AppLogger._initialized = False
