"""
NOVA — Wake Word Detection Module
Porcupine-based "Hey Nova" detection running in a background thread.
Emits wake_detected event when the keyword is heard.
"""

import threading
import asyncio
from typing import Callable, Optional
from utils.logger import setup_logger

logger = setup_logger(__name__)


class WakeWordDetector:
    """
    Continuously listens for the "Hey Nova" wake word using Picovoice Porcupine.
    Runs in a dedicated background thread to avoid blocking the event loop.
    """

    def __init__(
        self,
        access_key: str,
        keyword_path: str,
        sensitivity: float = 0.5,
        audio_device_index: int = -1,
    ):
        self.access_key = access_key
        self.keyword_path = keyword_path
        self.sensitivity = sensitivity
        self.audio_device_index = audio_device_index

        self._porcupine = None
        self._recorder = None
        self._thread: Optional[threading.Thread] = None
        self._stop_event = threading.Event()
        self._on_wake: Optional[Callable] = None
        self._loop: Optional[asyncio.AbstractEventLoop] = None

    def initialize(self):
        """Load Porcupine engine and audio recorder."""
        try:
            import pvporcupine
            from pvrecorder import PvRecorder

            self._porcupine = pvporcupine.create(
                access_key=self.access_key,
                keyword_paths=[self.keyword_path],
                sensitivities=[self.sensitivity],
            )
            self._recorder = PvRecorder(
                frame_length=self._porcupine.frame_length,
                device_index=self.audio_device_index,
            )
            logger.info(
                f"Wake word detector initialized "
                f"(sensitivity={self.sensitivity}, "
                f"frame_length={self._porcupine.frame_length})"
            )
        except ImportError:
            logger.error(
                "pvporcupine or pvrecorder not installed. "
                "Install with: pip install pvporcupine pvrecorder"
            )
            raise
        except Exception as e:
            logger.error(f"Wake word init failed: {e}")
            raise

    def start(self, on_wake: Callable, loop: asyncio.AbstractEventLoop):
        """
        Start listening in a background thread.

        Args:
            on_wake: Async callback invoked when wake word is detected.
            loop: The asyncio event loop to schedule the callback on.
        """
        if self._thread and self._thread.is_alive():
            logger.warning("Wake word detector already running")
            return

        if not self._porcupine:
            self.initialize()

        self._on_wake = on_wake
        self._loop = loop
        self._stop_event.clear()

        self._thread = threading.Thread(
            target=self._listen_loop,
            name="nova-wake-word",
            daemon=True,
        )
        self._thread.start()
        logger.info("🎤 Wake word detection started (background thread)")

    def _listen_loop(self):
        """Blocking loop that reads mic frames and checks for wake word."""
        if not self._recorder:
            logger.error("Cannot start wake word loop: Recorder not initialized")
            return

        self._recorder.start()
        try:
            while not self._stop_event.is_set():
                pcm = self._recorder.read()
                if pcm is None:
                    continue
                    
                keyword_index = self._porcupine.process(pcm)

                if keyword_index >= 0:
                    logger.info("✨ Wake word detected: 'Hey Nova'")
                    if self._on_wake and self._loop:
                        asyncio.run_coroutine_threadsafe(
                            self._on_wake(), self._loop
                        )
                    # Pause detection briefly to avoid double triggers
                    self._stop_event.wait(timeout=1.0)
        except Exception as e:
            if not self._stop_event.is_set():
                logger.error(f"Wake word loop error: {e}")
        finally:
            try:
                self._recorder.stop()
            except Exception:
                pass

    def stop(self):
        """Stop the detection loop."""
        self._stop_event.set()
        if self._thread and self._thread.is_alive():
            # Wait a bit for the thread to exit loop
            self._thread.join(timeout=1.0)
        logger.info("Wake word detection stopped")

    def pause(self):
        """Temporarily pause detection (e.g. while user is speaking)."""
        self._stop_event.set()
        try:
            if self._recorder:
                self._recorder.stop()
        except Exception:
            pass
        logger.debug("Wake word detection paused")

    def resume(self):
        """Resume detection after pause."""
        if self._on_wake and self._loop:
            if self._thread and self._thread.is_alive():
                logger.debug("Wake word detector already running")
                return
                
            self._stop_event.clear()
            self._thread = threading.Thread(
                target=self._listen_loop,
                name="nova-wake-word",
                daemon=True,
            )
            self._thread.start()
            logger.debug("Wake word detection resumed")

    def cleanup(self):
        """Release all resources."""
        self.stop()
        if self._porcupine:
            self._porcupine.delete()
            self._porcupine = None
        if self._recorder:
            self._recorder.delete()
            self._recorder = None
        logger.info("Wake word resources released")
