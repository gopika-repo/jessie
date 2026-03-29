"""
NOVA — WakeWordService Tests
Tests wake word detection lifecycle (init, start, stop, cleanup).
"""

import os
import sys
import pytest
from unittest.mock import MagicMock, AsyncMock, patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from services.wake_word_service import WakeWordService


class TestWakeWordServiceInit:
    def test_init_defaults(self):
        service = WakeWordService()
        assert service.porcupine is None
        assert service.recorder is None
        assert service.is_listening is False

    def test_init_reads_settings(self):
        service = WakeWordService()
        assert service.access_key is not None
        assert service.keyword_path is not None


class TestWakeWordServiceStopListening:
    def test_stop_listening_sets_flag(self):
        service = WakeWordService()
        service.is_listening = True
        service.recorder = MagicMock()

        service.stop_listening()

        assert service.is_listening is False
        service.recorder.stop.assert_called_once()

    def test_stop_listening_without_recorder(self):
        """stop_listening should be safe when recorder is None."""
        service = WakeWordService()
        service.is_listening = True
        service.recorder = None

        service.stop_listening()

        assert service.is_listening is False


class TestWakeWordServiceCleanup:
    def test_cleanup_deletes_porcupine(self):
        service = WakeWordService()
        service.porcupine = MagicMock()
        service.recorder = MagicMock()

        service.cleanup()

        service.porcupine.delete.assert_called_once()
        service.recorder.delete.assert_called_once()

    def test_cleanup_without_resources(self):
        """cleanup() should be safe when nothing is initialized."""
        service = WakeWordService()
        service.porcupine = None
        service.recorder = None

        # Should not raise
        service.cleanup()

    def test_cleanup_porcupine_only(self):
        """cleanup() with only porcupine set."""
        service = WakeWordService()
        service.porcupine = MagicMock()
        service.recorder = None

        service.cleanup()

        service.porcupine.delete.assert_called_once()

    def test_cleanup_recorder_only(self):
        """cleanup() with only recorder set."""
        service = WakeWordService()
        service.porcupine = None
        service.recorder = MagicMock()

        service.cleanup()

        service.recorder.delete.assert_called_once()
