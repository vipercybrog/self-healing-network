# =============================================================================
# utils/logger.py — Centralized logging configuration
# =============================================================================
"""
Sets up a shared logger that writes timestamped messages to both the console
and a log file (network.log).  Every other module imports `get_logger()` so
that all output goes through one consistent pipeline.
"""

import logging
import os

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
LOG_FILE = "network.log"
LOG_FORMAT = "%(asctime)s | %(levelname)-8s | %(name)-20s | %(message)s"
DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

# Keep track of whether we already configured the root logger
_configured = False


def get_logger(name: str = "SelfHealingNetwork") -> logging.Logger:
    """
    Return a logger with the given *name*.

    On the first call the root logger is configured with:
      • A StreamHandler  (console output)
      • A FileHandler    (writes to network.log in the working directory)

    Subsequent calls just return a child logger — no duplicate handlers.
    """
    global _configured

    logger = logging.getLogger(name)

    if not _configured:
        logger.setLevel(logging.DEBUG)

        # Console handler — shows INFO and above
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(logging.Formatter(LOG_FORMAT, DATE_FORMAT))

        # File handler — captures everything (DEBUG+)
        file_handler = logging.FileHandler(LOG_FILE, mode="a", encoding="utf-8")
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(logging.Formatter(LOG_FORMAT, DATE_FORMAT))

        logger.addHandler(console_handler)
        logger.addHandler(file_handler)

        _configured = True

    return logger
