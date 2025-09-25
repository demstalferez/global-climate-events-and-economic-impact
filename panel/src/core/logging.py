"""
Professional Logging System
===========================

Centralized logging configuration with file rotation, structured logging,
and performance monitoring.
"""

import logging
import logging.handlers
import sys
from pathlib import Path
from typing import Optional
from datetime import datetime

from .config import get_config


class ColorFormatter(logging.Formatter):
    """Colored console formatter for better readability."""

    COLORS = {
        'DEBUG': '\033[36m',      # Cyan
        'INFO': '\033[32m',       # Green
        'WARNING': '\033[33m',    # Yellow
        'ERROR': '\033[31m',      # Red
        'CRITICAL': '\033[35m',   # Magenta
    }
    RESET = '\033[0m'

    def format(self, record):
        log_color = self.COLORS.get(record.levelname, self.RESET)
        record.levelname = f"{log_color}{record.levelname}{self.RESET}"
        return super().format(record)


def setup_logging(config_manager=None) -> None:
    """
    Setup professional logging system with file and console handlers.

    Args:
        config_manager: Configuration manager instance
    """
    if config_manager is None:
        config_manager = get_config()

    log_config = config_manager.get_logging_config()

    # Create logs directory
    log_file_path = Path(log_config.log_file)
    log_file_path.parent.mkdir(parents=True, exist_ok=True)

    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(getattr(logging, log_config.level.upper()))

    # Clear existing handlers
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)

    # File handler with rotation
    if log_config.log_to_file:
        file_handler = logging.handlers.RotatingFileHandler(
            log_config.log_file,
            maxBytes=log_config.max_file_size,
            backupCount=log_config.backup_count,
            encoding='utf-8'
        )
        file_formatter = logging.Formatter(
            log_config.format,
            datefmt=log_config.date_format
        )
        file_handler.setFormatter(file_formatter)
        file_handler.setLevel(getattr(logging, log_config.level.upper()))
        root_logger.addHandler(file_handler)

    # Console handler with colors
    console_handler = logging.StreamHandler(sys.stdout)
    console_formatter = ColorFormatter(
        log_config.format,
        datefmt=log_config.date_format
    )
    console_handler.setFormatter(console_formatter)
    console_handler.setLevel(getattr(logging, log_config.level.upper()))
    root_logger.addHandler(console_handler)

    # Log startup message
    logger = logging.getLogger(__name__)
    logger.info(f"Logging system initialized - Level: {log_config.level}")


def get_logger(name: str) -> logging.Logger:
    """
    Get a logger instance for the given name.

    Args:
        name: Logger name (usually __name__)

    Returns:
        Logger instance
    """
    return logging.getLogger(name)


class PerformanceLogger:
    """Context manager for performance logging."""

    def __init__(self, operation: str, logger: Optional[logging.Logger] = None):
        self.operation = operation
        self.logger = logger or logging.getLogger(__name__)
        self.start_time = None

    def __enter__(self):
        self.start_time = datetime.now()
        self.logger.debug(f"Starting operation: {self.operation}")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.start_time:
            duration = (datetime.now() - self.start_time).total_seconds()
            if exc_type:
                self.logger.error(
                    f"Operation '{self.operation}' failed after {duration:.3f}s: {exc_val}"
                )
            else:
                self.logger.debug(f"Operation '{self.operation}' completed in {duration:.3f}s")