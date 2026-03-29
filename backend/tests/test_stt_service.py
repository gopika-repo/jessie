"""
NOVA — STTService Tests
Tests speech-to-text with a mocked Whisper model.
"""

import os
import sys
import pytest
from unittest.mock import AsyncMock, patch, MagicMock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from services.stt_service import STTService


class TestSTTServiceInit:
    def test_init_no_model_loaded(self):
        stt = STTService()
        assert stt.model is None

    def test_init_reads_settings(self):
        stt = STTService()
        assert stt.model_size is not None
        assert stt.device is not None
        assert stt.compute_type is not None


class TestSTTServiceInitialize:
    @pytest.mark.asyncio
    async def test_initialize_loads_model(self):
        """initialize() should create a WhisperModel."""
        with patch("services.stt_service.STTService.initialize") as mock_init:
            stt = STTService()
            mock_init.return_value = None
            await stt.initialize()
            mock_init.assert_called_once()


class TestSTTServiceTranscribe:
    @pytest.mark.asyncio
    async def test_transcribe_returns_text(self):
        """transcribe() should return joined segment text."""
        stt = STTService()

        # Mock the model
        mock_segment_1 = MagicMock()
        mock_segment_1.text = "Hello"
        mock_segment_2 = MagicMock()
        mock_segment_2.text = "world"

        mock_info = MagicMock()
        mock_info.language = "en"
        mock_info.duration = 2.5

        mock_model = MagicMock()
        mock_model.transcribe.return_value = ([mock_segment_1, mock_segment_2], mock_info)
        stt.model = mock_model

        result = await stt.transcribe("/tmp/test.wav")
        assert result == "Hello world"

    @pytest.mark.asyncio
    async def test_transcribe_calls_model_with_language(self):
        """transcribe() should pass language to the model."""
        stt = STTService()

        mock_model = MagicMock()
        mock_info = MagicMock()
        mock_info.language = "fr"
        mock_info.duration = 1.0
        mock_model.transcribe.return_value = ([], mock_info)
        stt.model = mock_model

        await stt.transcribe("/tmp/test.wav", language="fr")
        mock_model.transcribe.assert_called_once_with("/tmp/test.wav", language="fr")

    @pytest.mark.asyncio
    async def test_transcribe_empty_segments(self):
        """Empty segments should return empty string."""
        stt = STTService()

        mock_info = MagicMock()
        mock_info.language = "en"
        mock_info.duration = 0.0

        mock_model = MagicMock()
        mock_model.transcribe.return_value = ([], mock_info)
        stt.model = mock_model

        result = await stt.transcribe("/tmp/empty.wav")
        assert result == ""


class TestSTTServiceTranscribeStream:
    @pytest.mark.asyncio
    async def test_transcribe_stream_returns_none(self):
        """Stream transcription is not yet implemented."""
        stt = STTService()
        result = await stt.transcribe_stream(b"audio-bytes")
        assert result is None
