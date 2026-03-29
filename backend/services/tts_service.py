"""
NOVA — Text-to-Speech Service
Offline natural voice synthesis using Piper TTS.
"""

import subprocess
import tempfile
from pathlib import Path
from config import settings
from utils.logger import setup_logger

logger = setup_logger(__name__)


class TTSService:
    """Text-to-Speech using Piper TTS (offline, natural voice)."""

    def __init__(self):
        self.bin_path = str(Path(settings.PIPER_BIN_PATH).absolute())
        self.model_path = settings.PIPER_MODEL_PATH
        self.config_path = settings.PIPER_CONFIG_PATH
        self.speaker_id = settings.PIPER_SPEAKER_ID

    async def synthesize(self, text: str, output_path: str = None) -> str:
        """
        Convert text to speech audio.

        Args:
            text: The text to speak.
            output_path: Optional output WAV file path.

        Returns:
            Path to the generated WAV file.
        """
        if not output_path:
            output_path = tempfile.mktemp(suffix=".wav")

        try:
            cmd = [
                self.bin_path,
                "--model", self.model_path,
                "--config", self.config_path,
                "--speaker", str(self.speaker_id),
                "--output_file", output_path,
            ]

            process = subprocess.Popen(
                cmd,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            process.communicate(input=text.encode("utf-8"))

            if process.returncode == 0:
                logger.info(f"TTS generated: {output_path}")
                return output_path
            else:
                logger.error(f"TTS failed with return code {process.returncode}")
                return ""

        except FileNotFoundError:
            logger.error("Piper TTS binary not found. Install piper-tts.")
            return ""
        except Exception as e:
            logger.error(f"TTS error: {e}")
            return ""
