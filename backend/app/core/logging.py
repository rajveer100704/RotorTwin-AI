"""
Structured logging configuration.

Uses Python's built-in logging with JSON-like structured output
suitable for production log aggregation (ELK, Datadog, etc.).
"""
import logging
import sys
from datetime import datetime, timezone


class StructuredFormatter(logging.Formatter):
    """Produces structured log lines with timestamp, level, logger, and message."""

    def format(self, record: logging.LogRecord) -> str:
        timestamp = datetime.now(timezone.utc).isoformat()
        level = record.levelname
        logger_name = record.name
        message = record.getMessage()

        # Include exception info if present
        exc = ""
        if record.exc_info and record.exc_info[0]:
            exc = f" | exception={self.formatException(record.exc_info)}"

        return f"[{timestamp}] {level:8s} | {logger_name} | {message}{exc}"


def get_logger(name: str) -> logging.Logger:
    """
    Get a structured logger by name.

    Args:
        name: Logger name (typically __name__).

    Returns:
        Configured Logger instance.
    """
    logger = logging.getLogger(name)

    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(StructuredFormatter())
        logger.addHandler(handler)
        logger.setLevel(logging.INFO)

    return logger
