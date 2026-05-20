"""
logger.py
---------
Reusable logging utility for the Binance Futures Testnet Trading Bot.

Features:
- Dual output: rotating file handler + colored console handler
- ISO 8601 timestamps
- Module-level named loggers (one per module)
- Colored log levels in terminal using ANSI escape codes
"""

import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Optional

# ─────────────────────────────────────────────
# ANSI color codes for terminal output
# ─────────────────────────────────────────────
RESET = "\033[0m"
BOLD = "\033[1m"

COLORS = {
    "DEBUG": "\033[36m",     # Cyan
    "INFO": "\033[32m",      # Green
    "WARNING": "\033[33m",   # Yellow
    "ERROR": "\033[31m",     # Red
    "CRITICAL": "\033[41m",  # Red background
}


class ColoredFormatter(logging.Formatter):
    """
    Custom log formatter that adds ANSI color codes to the log level
    name in console output for improved readability.
    """

    def __init__(self, fmt: str, datefmt: Optional[str] = None) -> None:
        super().__init__(fmt=fmt, datefmt=datefmt)

    def format(self, record: logging.LogRecord) -> str:
        # Save original levelname
        original_levelname = record.levelname
        color = COLORS.get(record.levelname, RESET)
        # Apply color + bold to the level name
        record.levelname = f"{color}{BOLD}{record.levelname:<8}{RESET}"
        formatted = super().format(record)
        # Restore original levelname so other handlers are unaffected
        record.levelname = original_levelname
        return formatted


# ─────────────────────────────────────────────
# Log format strings
# ─────────────────────────────────────────────
FILE_FORMAT = (
    "[%(asctime)s] [%(levelname)-8s] [%(name)s:%(lineno)d] %(message)s"
)
CONSOLE_FORMAT = (
    "[%(asctime)s] [%(levelname)s] [%(name)s] %(message)s"
)
DATE_FORMAT = "%Y-%m-%dT%H:%M:%S"


def setup_logger(
    name: str,
    log_file: Optional[Path] = None,
    level: str = "INFO",
) -> logging.Logger:
    """
    Create and configure a named logger with both file and console handlers.

    Args:
        name:     Logger name (typically __name__ of the calling module).
        log_file: Absolute path to the log file. If None, falls back to
                  app/config.LOG_FILE.
        level:    Minimum log level string (DEBUG, INFO, WARNING, ERROR, CRITICAL).

    Returns:
        Configured logging.Logger instance.
    """
    # Resolve log file path
    if log_file is None:
        # Import here to avoid circular imports at module load time
        from app.config import LOG_FILE, LOG_DIR
        log_file = LOG_FILE
        log_dir = LOG_DIR
    else:
        log_dir = log_file.parent

    # Ensure the logs directory exists
    log_dir.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger(name)

    # Prevent duplicate handlers if logger already configured
    if logger.handlers:
        return logger

    numeric_level = getattr(logging, level.upper(), logging.INFO)
    logger.setLevel(numeric_level)

    # ── File handler (rotating, max 5 MB, keep 5 backups) ──────────────
    file_handler = RotatingFileHandler(
        filename=log_file,
        mode="a",
        maxBytes=5 * 1024 * 1024,  # 5 MB
        backupCount=5,
        encoding="utf-8",
    )
    file_handler.setLevel(numeric_level)
    file_handler.setFormatter(
        logging.Formatter(fmt=FILE_FORMAT, datefmt=DATE_FORMAT)
    )

    # ── Console handler (colored) ───────────────────────────────────────
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(numeric_level)
    console_handler.setFormatter(
        ColoredFormatter(fmt=CONSOLE_FORMAT, datefmt=DATE_FORMAT)
    )

    logger.addHandler(file_handler)
    logger.addHandler(console_handler)

    # Prevent log records from propagating to the root logger
    logger.propagate = False

    return logger


def get_logger(name: str) -> logging.Logger:
    """
    Retrieve an already-configured logger or create a new one.

    This is the primary entry point for all modules in the project.

    Usage:
        from app.utils.logger import get_logger
        logger = get_logger(__name__)

    Args:
        name: Logger name (pass __name__ from the calling module).

    Returns:
        logging.Logger instance.
    """
    logger = logging.getLogger(name)
    if not logger.handlers:
        return setup_logger(name)
    return logger
