"""
NOVA — TTSService Tests
Tests text-to-speech with mocked subprocess calls.
"""

import os
import sys
import pytest
from unittest.mock import patch, MagicMock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from services.tts_service import TTSService


class TestTTSServiceInit:
    def test_init_reads_settings(self):
        tts = TTSService()
        assert tts.model_path is not None
        assert tts.config_path is not None
        assert isinstance(tts.speaker_id, int)


class TestTTSServiceSynthesize:
    @pytest.mark.asyncio
    async def test_synthesize_success(self):
        """Successful synthesis should return the output path."""
        with patch("services.tts_service.subprocess.Popen") as MockPopen:
            mock_process = MagicMock()
            mock_process.communicate.return_value = (b"", b"")
            mock_process.returncode = 0
            MockPopen.return_value = mock_process

            tts = TTSService()
            result = await tts.synthesize("Hello world", output_path="/tmp/test.wav")

            assert result == "/tmp/test.wav"
            MockPopen.assert_called_once()

    @pytest.mark.asyncio
    async def test_synthesize_passes_correct_args(self):
        """Piper CLI args should include model, config, speaker, and output."""
        with patch("services.tts_service.subprocess.Popen") as MockPopen:
            mock_process = MagicMock()
            mock_process.communicate.return_value = (b"", b"")
            mock_process.returncode = 0
            MockPopen.return_value = mock_process

            tts = TTSService()
            await tts.synthesize("test", output_path="/tmp/out.wav")

            cmd = MockPopen.call_args[0][0]
            assert "piper" in cmd[0]
            assert "--model" in cmd
            assert "--config" in cmd
            assert "--speaker" in cmd
            assert "--output_file" in cmd
            assert "/tmp/out.wav" in cmd

    @pytest.mark.asyncio
    async def test_synthesize_sends_text_to_stdin(self):
        """Text should be sent to Piper's stdin."""
        with patch("services.tts_service.subprocess.Popen") as MockPopen:
            mock_process = MagicMock()
            mock_process.communicate.return_value = (b"", b"")
            mock_process.returncode = 0
            MockPopen.return_value = mock_process

            tts = TTSService()
            await tts.synthesize("Hello Nova", output_path="/tmp/out.wav")

            mock_process.communicate.assert_called_once_with(input=b"Hello Nova")

    @pytest.mark.asyncio
    async def test_synthesize_nonzero_exit_returns_empty(self):
        """Non-zero return code should return empty string."""
        with patch("services.tts_service.subprocess.Popen") as MockPopen:
            mock_process = MagicMock()
            mock_process.communicate.return_value = (b"", b"error")
            mock_process.returncode = 1
            MockPopen.return_value = mock_process

            tts = TTSService()
            result = await tts.synthesize("fail", output_path="/tmp/out.wav")

            assert result == ""

    @pytest.mark.asyncio
    async def test_synthesize_piper_not_found(self):
        """FileNotFoundError (piper not installed) should return empty string."""
        with patch("services.tts_service.subprocess.Popen") as MockPopen:
            MockPopen.side_effect = FileNotFoundError("piper not found")

            tts = TTSService()
            result = await tts.synthesize("test", output_path="/tmp/out.wav")

            assert result == ""

    @pytest.mark.asyncio
    async def test_synthesize_generic_error(self):
        """Unexpected errors should be caught and return empty string."""
        with patch("services.tts_service.subprocess.Popen") as MockPopen:
            MockPopen.side_effect = OSError("Permission denied")

            tts = TTSService()
            result = await tts.synthesize("test", output_path="/tmp/out.wav")

            assert result == ""

    @pytest.mark.asyncio
    async def test_synthesize_creates_temp_file_when_no_output_path(self):
        """When no output_path given, should create a temp file."""
        with patch("services.tts_service.subprocess.Popen") as MockPopen:
            mock_process = MagicMock()
            mock_process.communicate.return_value = (b"", b"")
            mock_process.returncode = 0
            MockPopen.return_value = mock_process

            tts = TTSService()
            result = await tts.synthesize("test")

            # Should return a path ending with .wav
            assert result.endswith(".wav")
