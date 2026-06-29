import logging
import os
from config import LOG_PATH, LOG_FORMAT, LOG_DATEFMT, LOG_LEVEL


def setup_logging() -> logging.Logger:
    os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)

    level = getattr(logging, LOG_LEVEL.upper(), logging.DEBUG)

    formatter = logging.Formatter(fmt=LOG_FORMAT, datefmt=LOG_DATEFMT)

    # File handler — full debug trace
    file_handler = logging.FileHandler(LOG_PATH, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)

    # Console handler — INFO and above only so the CLI stays clean
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.WARNING)
    console_handler.setFormatter(formatter)

    root_logger = logging.getLogger()
    root_logger.setLevel(level)
    if not root_logger.handlers:
        root_logger.addHandler(file_handler)
        root_logger.addHandler(console_handler)

    return logging.getLogger("kpi_analytics")


def banner() -> str:
    line = "=" * 68
    title = "KPI ANALYTICS APPLICATION".center(68)
    return f"\n{line}\n{title}\n{line}\n"


def divider() -> str:
    return "-" * 68
