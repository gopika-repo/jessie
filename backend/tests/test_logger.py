"""
NOVA — Logger Tests
Validates that setup_logger returns a usable Loguru logger instance.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from utils.logger import setup_logger


class TestLogger:
    def test_setup_logger_returns_logger(self):
        """setup_logger should return a loguru logger instance."""
        log = setup_logger("test_module")
        assert log is not None

    def test_logger_has_info_method(self):
        log = setup_logger("test_module")
        assert callable(getattr(log, "info", None))

    def test_logger_has_debug_method(self):
        log = setup_logger("test_module")
        assert callable(getattr(log, "debug", None))

    def test_logger_has_error_method(self):
        log = setup_logger("test_module")
        assert callable(getattr(log, "error", None))

    def test_logger_has_warning_method(self):
        log = setup_logger("test_module")
        assert callable(getattr(log, "warning", None))

    def test_logger_can_log_without_error(self):
        """Ensure calling log methods doesn't raise exceptions."""
        log = setup_logger("test_module")
        log.info("Test info message")
        log.debug("Test debug message")
        log.warning("Test warning message")
        log.error("Test error message")

    def test_different_names_return_loggers(self):
        """Different module names should all return valid loggers."""
        log1 = setup_logger("module_a")
        log2 = setup_logger("module_b")
        assert log1 is not None
        assert log2 is not None
