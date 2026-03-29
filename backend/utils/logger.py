"""
NOVA — Logger Configuration
Structured logging using Loguru.
"""

import sys
from loguru import logger as _logger
from config import settings


def setup_logger(name: str = "nova"):
    """
    Configure and return a Loguru logger instance.

    Args:
        name: Logger namespace.

    Returns:
        Configured logger.
    """
    _logger.remove()

    log_format = (
        "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
        "<level>{level: <8}</level> | "
        "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
        "<level>{message}</level>"
    )

    _logger.add(
        sys.stderr,
        format=log_format,
        level=settings.LOG_LEVEL.upper(),
        colorize=True,
    )

    _logger.add(
        "../logs/nova_{time:YYYY-MM-DD}.log",
        format=log_format,
        level="DEBUG",
        rotation="10 MB",
        retention="30 days",
        compression="zip",
    )

    return _logger.bind(name=name)
