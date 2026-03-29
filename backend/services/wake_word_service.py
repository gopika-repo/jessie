"""
NOVA — Wake Word Detection Service
Uses Porcupine for "Hey Nova" wake word detection.
"""

from config import settings
from utils.logger import setup_logger

logger = setup_logger(__name__)


class WakeWordService:
    """Listens for the "Hey Nova" wake word using Picovoice Porcupine."""

    def __init__(self):
        self.access_key = settings.PORCUPINE_ACCESS_KEY
        self.keyword_path = settings.PORCUPINE_KEYWORD_PATH
        self.porcupine = None
        self.recorder = None
        self.is_listening = False

    async def initialize(self):
        """Initialize Porcupine and the audio recorder."""
        try:
            import pvporcupine
            import pvrecorder

            self.porcupine = pvporcupine.create(
                access_key=self.access_key,
                keyword_paths=[self.keyword_path],
            )
            self.recorder = pvrecorder.PvRecorder(
                frame_length=self.porcupine.frame_length,
            )
            logger.info("Wake word detector initialized")
        except Exception as e:
            logger.error(f"Failed to initialize wake word detector: {e}")

    async def start_listening(self, on_wake_word):
        """
        Start listening for the wake word in a background loop.

        Args:
            on_wake_word: Async callback invoked when wake word is detected.
        """
        if not self.porcupine or not self.recorder:
            await self.initialize()

        self.is_listening = True
        self.recorder.start()
        logger.info("Wake word listening started")

        try:
            while self.is_listening:
                pcm = self.recorder.read()
                keyword_index = self.porcupine.process(pcm)
                if keyword_index >= 0:
                    logger.info("🎤 Wake word detected: Hey Nova!")
                    await on_wake_word()
        finally:
            self.stop_listening()

    def stop_listening(self):
        """Stop wake word detection."""
        self.is_listening = False
        if self.recorder:
            self.recorder.stop()
        logger.info("Wake word listening stopped")

    def cleanup(self):
        """Release resources."""
        if self.porcupine:
            self.porcupine.delete()
        if self.recorder:
            self.recorder.delete()
