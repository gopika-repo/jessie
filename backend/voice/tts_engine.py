"""
NOVA — Text-to-Speech Engine (Piper TTS)
Loads the Piper model once, synthesizes speech, and streams audio to speakers.
Uses a threaded queue to handle sequential playback without blocking.
"""

import io
import wave
import queue
import threading
import subprocess
import tempfile
import os
import numpy as np
from typing import Optional
from utils.logger import setup_logger

logger = setup_logger(__name__)


class TTSEngine:
    """
    Text-to-speech using Piper TTS.
    Model is loaded via CLI. Synthesized audio is queued and played
    sequentially through a dedicated speaker thread.
    """

    def __init__(
        self,
        model_path: str = "./models/piper/en_US-lessac-medium.onnx",
        config_path: str = "./models/piper/en_US-lessac-medium.onnx.json",
        binary_path: str = "./models/piper/piper/piper.exe",
        speaker_id: int = 0,
        length_scale: float = 1.0,
        sentence_silence: float = 0.3,
        output_sample_rate: int = 22050,
        audio_device_index: Optional[int] = None,
    ):
        self.model_path = model_path
        self.config_path = config_path
        self.binary_path = binary_path
        self.speaker_id = speaker_id
        self.length_scale = length_scale
        self.sentence_silence = sentence_silence
        self.output_sample_rate = output_sample_rate
        self.audio_device_index = audio_device_index

        self._playback_queue: queue.Queue = queue.Queue()
        self._playback_thread: Optional[threading.Thread] = None
        self._stop_event = threading.Event()
        self._is_speaking = False

    def initialize(self):
        """Verify the binary and model files exist."""
        # Check if files exist
        if not os.path.exists(self.binary_path):
            logger.warning(f"Piper binary not found at: {self.binary_path}")
        if not os.path.exists(self.model_path):
            logger.warning(f"Piper model not found at: {self.model_path}")
        logger.info("TTS Engine initialized (using binary CLI)")

    def start(self):
        """Start the background playback thread."""
        self.initialize()
            
        if self._playback_thread is not None and self._playback_thread.is_alive():  # type: ignore
            return

        self._stop_event.clear()
        self._playback_thread = threading.Thread(
            target=self._playback_loop,
            name="nova-tts-speaker",
            daemon=True,
        )
        self._playback_thread.start()  # type: ignore
        logger.info("TTS playback thread started")

    def _playback_loop(self):
        """Continuously plays audio from the queue."""
        import sounddevice as sd
        import numpy as np

        while not self._stop_event.is_set():
            try:
                # audio_data is already a numpy array of int16
                audio_data = self._playback_queue.get(timeout=0.5)
            except queue.Empty:
                continue

            if audio_data is None:  # poison pill
                break

            try:
                self._is_speaking = True
                sd.play(
                    audio_data,
                    samplerate=self.output_sample_rate,
                    device=self.audio_device_index,
                )
                sd.wait()  # block until playback completes

            except Exception as e:
                logger.error(f"Playback error: {e}")
            finally:
                self._is_speaking = False
                self._playback_queue.task_done()

    def synthesize(self, text: str) -> Optional[np.ndarray]:
        """
        Synthesize text to raw PCM data using Piper CLI.

        Args:
            text: The text to speak.

        Returns:
            Numpy array of int16 PCM data, or None on failure.
        """
        if not text.strip():
            return None

        import numpy as np

        # Create a temp file for output since reading from stdout
        # can sometimes be messy with binary data on Windows.
        # But piper supports writing to stdout too.
        try:
            cmd = [
                self.binary_path,
                "--model", self.model_path,
                "--config", self.config_path,
                "--output-raw",  # we want raw PCM
                "--speaker", str(self.speaker_id),
                "--length-scale", str(self.length_scale),
                "--sentence-silence", str(self.sentence_silence),
            ]
            
            # Start piper process
            proc = subprocess.Popen(
                cmd,
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
            )
            
            # Send text and get raw PCM
            stdout, stderr = proc.communicate(input=text.encode("utf-8"))  # type: ignore
            
            if proc.returncode != 0:
                logger.error(f"Piper CLI error ({proc.returncode}): {stderr.decode() if stderr else 'unknown error'}")
                return None

            if not stdout:
                logger.warning("Piper produced no audio")
                return None
                
            audio = np.frombuffer(stdout, dtype=np.int16)
            logger.info(
                f"TTS synthesized: {len(text)} chars → "
                f"{len(audio)} samples"
            )
            return audio

        except Exception as e:
            logger.error(f"TTS synthesis error: {e}")
            return None

    def speak(self, text: str):
        """
        Synthesize and queue audio for playback.
        Non-blocking — returns immediately.

        Args:
            text: The text to speak.
        """
        audio_data = self.synthesize(text)
        if audio_data is not None:
            self._playback_queue.put(audio_data)
            logger.debug(f"Queued TTS: \"{text[:50]}...\"")

    def speak_blocking(self, text: str):
        """Synthesize and play, blocking until playback completes."""
        audio = self.synthesize(text)
        if audio is None:
            return

        import sounddevice as sd
        import numpy as np

        self._is_speaking = True
        try:
            sd.play(audio, samplerate=self.output_sample_rate, device=self.audio_device_index)
            sd.wait()
        except Exception as e:
            logger.error(f"Blocking playback error: {e}")
        finally:
            self._is_speaking = False

    def cancel(self):
        """Cancel all queued audio and stop current playback."""
        import sounddevice as sd

        # Clear queue
        while not self._playback_queue.empty():
            try:
                self._playback_queue.get_nowait()
                self._playback_queue.task_done()
            except queue.Empty:
                break

        # Stop current playback
        try:
            sd.stop()
        except Exception:
            pass
        self._is_speaking = False
        logger.info("TTS playback cancelled")

    @property
    def is_speaking(self) -> bool:
        return self._is_speaking

    def stop(self):
        """Shut down the playback thread."""
        self._stop_event.set()
        self._playback_queue.put(None)  # poison pill
        if self._playback_thread is not None and self._playback_thread.is_alive():  # type: ignore
            self._playback_thread.join(timeout=3.0)  # type: ignore
        logger.info("TTS engine stopped")
