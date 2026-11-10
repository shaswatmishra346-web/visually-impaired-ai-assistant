"""
Structured Logging Configuration
Provides JSON-formatted logging with request ID correlation.
Falls back to stdlib JSON if python-json-logger is not available.
"""

import json
import logging
import sys
from datetime import UTC, datetime

# Try to import python-json-logger, fallback to stdlib
try:
    from pythonjsonlogger import jsonlogger
    HAS_JSON_LOGGER = True
except ImportError:
    HAS_JSON_LOGGER = False
    jsonlogger = None


class StdlibJsonFormatter(logging.Formatter):
    """JSON formatter using Python stdlib only (fallback)."""

    def format(self, record: logging.LogRecord) -> str:
        log_record = {
            "timestamp": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }

        # Add request ID if available
        if hasattr(record, "request_id"):
            log_record["request_id"] = record.request_id

        # Add extra fields from record
        for key, value in record.__dict__.items():
            if key not in ["name", "msg", "args", "created", "filename", "funcName",
                          "levelname", "levelno", "lineno", "module", "msecs",
                          "message", "name", "pathname", "process", "processName",
                          "relativeCreated", "thread", "threadName", "exc_info",
                          "exc_text", "stack_info", "request_id"]:
                log_record[key] = value

        # Handle exceptions
        if record.exc_info:
            log_record["exception"] = self.formatException(record.exc_info)

        return json.dumps(log_record, default=str)


class CustomJsonFormatter(jsonlogger.JsonFormatter if HAS_JSON_LOGGER else StdlibJsonFormatter):
    """Custom JSON formatter with additional fields."""

    def add_fields(self, log_record: dict, record: logging.LogRecord, message_dict: dict) -> None:
        # Add fields BEFORE super().add_fields() so rename_fields can find them
        # Add timestamp
        log_record["timestamp"] = datetime.now(UTC).isoformat().replace("+00:00", "Z")

        # Add level (will be renamed to "severity" by rename_fields)
        log_record["level"] = record.levelname

        # Add logger name (will be renamed to "component" by rename_fields)
        log_record["logger"] = record.name

        # Add request ID if available
        if hasattr(record, "request_id"):
            log_record["request_id"] = record.request_id

        # Add extra fields from record
        for key, value in record.__dict__.items():
            if key not in ["name", "msg", "args", "created", "filename", "funcName",
                          "levelname", "levelno", "lineno", "module", "msecs",
                          "message", "name", "pathname", "process", "processName",
                          "relativeCreated", "thread", "threadName", "exc_info",
                          "exc_text", "stack_info", "request_id"]:
                log_record[key] = value

        if HAS_JSON_LOGGER:
            super().add_fields(log_record, record, message_dict)


def setup_structured_logging(
    level: str = "INFO",
    json_format: bool = True,
    include_request_id: bool = True
) -> None:
    """
    Set up structured logging for the application.

    Args:
        level: Log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        json_format: Whether to use JSON formatting
        include_request_id: Whether to include request ID in logs
    """
    log_level = getattr(logging, level.upper(), logging.INFO)

    # Clear existing handlers
    root_logger = logging.getLogger()
    root_logger.handlers.clear()

    # Create handler
    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(log_level)

    if json_format:
        if HAS_JSON_LOGGER:
            formatter = CustomJsonFormatter(
                "%(timestamp)s %(level)s %(name)s %(message)s",
                rename_fields={"level": "severity", "logger": "component"}
            )
        else:
            formatter = StdlibJsonFormatter()
    else:
        formatter = logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        )

    handler.setFormatter(formatter)
    root_logger.addHandler(handler)
    root_logger.setLevel(log_level)

    # Suppress noisy loggers
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)
    logging.getLogger("urllib3").setLevel(logging.WARNING)
    logging.getLogger("asyncio").setLevel(logging.WARNING)

    if not HAS_JSON_LOGGER:
        logging.getLogger(__name__).warning(
            "python-json-logger not installed, using stdlib JSON fallback. "
            "Install 'python-json-logger' for enhanced formatting."
        )


class RequestIdFilter(logging.Filter):
    """Filter to add request ID to log records."""

    def __init__(self, request_id_getter):
        super().__init__()
        self.request_id_getter = request_id_getter

    def filter(self, record: logging.LogRecord) -> bool:
        request_id = self.request_id_getter()
        if request_id:
            record.request_id = request_id
        return True


def get_logger(name: str) -> logging.Logger:
    """Get a logger instance with the given name."""
    return logging.getLogger(name)