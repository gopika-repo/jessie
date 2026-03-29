"""
NOVA — Speech-to-Text Service
Real-time transcription using Faster-Whisper.
"""

from typing import Optional
from config import settings
from utils.logger import setup_logger

logger = setup_logger(__name__)


class STTService:
    """Speech-to-Text using Faster-Whisper (local, real-time)."""

    def __init__(self):
        self.model_size = settings.WHISPER_MODEL_SIZE
        self.device = settings.WHISPER_DEVICE
        self.compute_type = settings.WHISPER_COMPUTE_TYPE
        self.model = None

    async def initialize(self):
        """Load the Whisper model."""
        try:
            from faster_whisper import WhisperModel

            logger.info(f"Loading Whisper model: {self.model_size}")
            self.model = WhisperModel(
                self.model_size,
                device=self.device,
                compute_type=self.compute_type,
            )
            logger.info("Whisper model loaded successfully")
        except Exception as e:
            logger.error(f"Failed to load Whisper model: {e}")

    async def transcribe(self, audio_path: str, language: str = "en") -> str:
        """
        Transcribe an audio file to text.

        Args:
            audio_path: Path to the audio file.
            language: Language code (default: English).

        Returns:
            Transcribed text string.
        """
        if not self.model:
            await self.initialize()

        segments, info = self.model.transcribe(audio_path, language=language)
        text = " ".join([segment.text for segment in segments]).strip()
        logger.info(f"Transcription ({info.language}, {info.duration:.1f}s): {text[:80]}")
        return text

    async def transcribe_stream(self, audio_chunk: bytes) -> Optional[str]:
        """
        Transcribe a streaming audio chunk. Returns partial text.
        TODO: Implement streaming VAD + chunked transcription.
        """
        logger.debug("Stream transcription not yet implemented")
        return None
