"""
NOVA — Voice Pipeline Orchestrator
Connects wake word → recording → transcription → LLM → TTS into a
seamless end-to-end flow. Emits events via a callback for the WebSocket.
"""

import asyncio
import yaml
import os
from pathlib import Path
from typing import Callable, Optional, Any
from utils.logger import setup_logger

logger = setup_logger(__name__)

# ── Load voice config ────────────────────────────────────────────
_config_path = Path(__file__).parent / "config.yaml"
if _config_path.exists():
    with open(_config_path, "r") as f:
        VOICE_CONFIG = yaml.safe_load(f)
else:
    VOICE_CONFIG = {}
    logger.warning("voice/config.yaml not found — using defaults")


def _cfg(section: str, key: str, default: Any = None) -> Any:
    """Helper to read nested config values."""
    return VOICE_CONFIG.get(section, {}).get(key, default)


class VoicePipeline:
    """
    Orchestrates the full voice pipeline:
    1. Wake word detection → "Hey Nova"
    2. Audio recording with VAD → captures user speech
    3. Transcription → Faster-Whisper
    4. (External) LLM processing → handled by caller
    5. TTS response → Piper plays response audio

    Events are emitted via `on_event(event_dict)` callback for WebSocket.
    """

    def __init__(
        self,
        on_event: Optional[Callable] = None,
        process_command: Optional[Callable] = None,
    ):
        """
        Args:
            on_event: Async callback receiving event dicts for WebSocket.
            process_command: Async callback that takes transcribed text
                             and returns a response string.
        """
        self.on_event = on_event
        self.process_command = process_command

        self._wake_detector = None
        self._recorder = None
        self._transcriber = None
        self._tts = None
        self._loop: Optional[asyncio.AbstractEventLoop] = None
        self._is_running = False

    # ── Initialization ────────────────────────────────────────────

    def _init_wake_word(self):
        from voice.wake_word import WakeWordDetector

        self._wake_detector = WakeWordDetector(
            access_key=_cfg("wake_word", "access_key", ""),
            keyword_path=_cfg("wake_word", "keyword_path", ""),
            sensitivity=_cfg("wake_word", "sensitivity", 0.5),
            audio_device_index=_cfg("wake_word", "audio_device_index", -1),
        )

    def _init_recorder(self):
        from voice.recorder import AudioRecorder

        self._recorder = AudioRecorder(
            sample_rate=_cfg("recorder", "sample_rate", 16000),
            channels=_cfg("recorder", "channels", 1),
            frame_duration_ms=_cfg("recorder", "frame_duration_ms", 30),
            silence_threshold_sec=_cfg("recorder", "silence_threshold_sec", 1.5),
            max_recording_sec=_cfg("recorder", "max_recording_sec", 30),
            vad_aggressiveness=_cfg("recorder", "vad_aggressiveness", 2),
            audio_device_index=_cfg("recorder", "audio_device_index"),
        )

    def _init_transcriber(self):
        from voice.transcriber import Transcriber

        self._transcriber = Transcriber(
            model_size=_cfg("transcriber", "model_size", "base.en"),
            device=_cfg("transcriber", "device", "auto"),
            compute_type=_cfg("transcriber", "compute_type", "int8"),
            language=_cfg("transcriber", "language", "en"),
            beam_size=_cfg("transcriber", "beam_size", 5),
            vad_filter=_cfg("transcriber", "vad_filter", True),
            word_timestamps=_cfg("transcriber", "word_timestamps", True),
        )

    def _init_tts(self):
        from voice.tts_engine import TTSEngine

        self._tts = TTSEngine(
            binary_path=_cfg("tts", "binary_path", "./models/piper/piper/piper.exe"),
            model_path=_cfg("tts", "model_path", ""),
            config_path=_cfg("tts", "config_path", ""),
            speaker_id=_cfg("tts", "speaker_id", 0),
            length_scale=_cfg("tts", "length_scale", 1.0),
            sentence_silence=_cfg("tts", "sentence_silence", 0.3),
            output_sample_rate=_cfg("tts", "output_sample_rate", 22050),
            audio_device_index=_cfg("tts", "audio_device_index"),
        )
        self._tts.start()

    # ── Event Emission ────────────────────────────────────────────

    async def _emit(self, event: dict):
        """Dispatch event to the WebSocket callback."""
        if self.on_event:
            try:
                await self.on_event(event)
            except Exception as e:
                logger.error(f"Event emission failed: {e}")
        logger.debug(f"Event: {event.get('type', 'unknown')}")

    # ── Pipeline Lifecycle ────────────────────────────────────────

    async def start(self):
        """Initialize all components and start the wake word listener."""
        self._loop = asyncio.get_running_loop()
        self._is_running = True

        logger.info("🚀 Voice pipeline starting...")

        # Init components (lazy — they'll load models on first use)
        self._init_recorder()
        self._init_transcriber()
        self._init_tts()

        # Pre-load the transcription model in background
        await asyncio.get_running_loop().run_in_executor(
            None, self._transcriber.load_model
        )

        # Start wake word if configured
        if _cfg("pipeline", "auto_start_wake_word", True):
            try:
                self._init_wake_word()
                self._wake_detector.start(
                    on_wake=self._on_wake_word,
                    loop=self._loop,
                )
            except Exception as e:
                logger.warning(
                    f"Wake word not available: {e}. "
                    "Voice pipeline will work via manual trigger."
                )

        await self._emit({"type": "idle"})
        logger.info("✅ Voice pipeline ready")

    async def stop(self):
        """Shut down all components."""
        self._is_running = False

        if self._wake_detector:
            self._wake_detector.cleanup()
        if self._tts:
            self._tts.stop()

        await self._emit({"type": "idle"})
        logger.info("Voice pipeline stopped")

    # ── Wake Word Handler ─────────────────────────────────────────

    async def _on_wake_word(self):
        """Called when 'Hey Nova' is detected."""
        logger.info("🎤 Wake word triggered — starting voice flow")
        await self._emit({"type": "wake_detected"})

        # Pause wake word detection during conversation
        if self._wake_detector:
            self._wake_detector.pause()

        try:
            await self.process_voice()
        finally:
            # Resume wake word detection
            if self._wake_detector:
                self._wake_detector.resume()

    # ── Manual Trigger ────────────────────────────────────────────

    async def trigger(self):
        """
        Manually trigger the voice pipeline (e.g. from UI button).
        Same flow as wake word, but without the wake word step.
        """
        if self._wake_detector:
            self._wake_detector.pause()

        try:
            await self.process_voice()
        finally:
            if self._wake_detector:
                self._wake_detector.resume()

    # ── Core Voice Flow ───────────────────────────────────────────

    async def process_voice(self):
        """
        Full voice flow:
        1. Record audio with VAD
        2. Transcribe with streaming results
        3. Send to LLM for response
        4. Speak the response
        """
        loop = asyncio.get_running_loop()

        # ── Step 1: Record ────────────────────────────────────────
        await self._emit({"type": "recording_start"})

        async def send_level(level: float):
            await self._emit({"type": "audio_level", "level": level})

        # Record in thread (blocking I/O)
        def record_sync():
            def on_level(lvl):
                asyncio.run_coroutine_threadsafe(
                    send_level(lvl), self._loop
                )
            return self._recorder.record(on_audio_level=on_level)

        wav_bytes = await loop.run_in_executor(None, record_sync)

        if not wav_bytes:
            logger.warning("No audio captured — returning to idle")
            await self._emit({"type": "idle"})
            return

        # ── Step 2: Transcribe ────────────────────────────────────
        emit_partial = _cfg("pipeline", "emit_partial_transcripts", True)
        final_text = ""

        if emit_partial:
            # Stream partial results as they are produced
            def transcribe_and_emit():
                nonlocal final_text
                try:
                    for partial in self._transcriber.transcribe_streaming(wav_bytes):
                        # Schedule emission on the main event loop
                        asyncio.run_coroutine_threadsafe(
                            self._emit({
                                "type": "transcript",
                                "text": partial["text"],
                                "is_final": partial["is_final"],
                            }), 
                            self._loop
                        )
                        if partial["is_final"]:
                            final_text = partial["text"]
                except Exception as e:
                    logger.error(f"Streaming transcription failed: {e}")

            await loop.run_in_executor(None, transcribe_and_emit)
        else:
            # Single-shot transcription
            result = await loop.run_in_executor(
                None, self._transcriber.transcribe_bytes, wav_bytes
            )
            final_text = result["text"]
            await self._emit({
                "type": "transcript",
                "text": final_text,
                "is_final": True,
            })

        if not final_text.strip():
            logger.warning("Empty transcription — returning to idle")
            await self._emit({"type": "idle"})
            return

        # ── Step 3: Process Command (LLM) ─────────────────────────
        await self._emit({"type": "thinking"})

        response_text = ""
        if self.process_command:
            try:
                response_text = await asyncio.wait_for(
                    self.process_command(final_text),
                    timeout=_cfg("pipeline", "response_timeout_sec", 30),
                )
            except asyncio.TimeoutError:
                response_text = "Sorry, I took too long to respond."
                logger.error("LLM response timed out")
            except Exception as e:
                response_text = "Sorry, I encountered an error."
                logger.error(f"Command processing error: {e}")
        else:
            response_text = f"I heard you say: {final_text}"

        # ── Step 4: Speak Response (TTS) ──────────────────────────
        await self._emit({
            "type": "speaking",
            "text": response_text,
        })

        if self._tts:
            await loop.run_in_executor(
                None, self._tts.speak_blocking, response_text
            )

        # ── Done → Idle ──────────────────────────────────────────
        await self._emit({"type": "idle"})

    # ── Text-only Command (No Voice) ──────────────────────────────

    async def process_text(self, text: str) -> str:
        """
        Process a text command (skips recording/transcription).
        Still uses TTS for the response.

        Args:
            text: The user's text command.

        Returns:
            The response text.
        """
        await self._emit({
            "type": "transcript",
            "text": text,
            "is_final": True,
        })
        await self._emit({"type": "thinking"})

        response_text = ""
        if self.process_command:
            try:
                response_text = await self.process_command(text)
            except Exception as e:
                response_text = "Sorry, I encountered an error."
                logger.error(f"Text command error: {e}")
        else:
            response_text = f"Echo: {text}"

        await self._emit({"type": "speaking", "text": response_text})

        if self._tts:
            loop = asyncio.get_running_loop()
            await loop.run_in_executor(
                None, self._tts.speak_blocking, response_text
            )

        await self._emit({"type": "idle"})
        return response_text

    @property
    def is_running(self) -> bool:
        return self._is_running
