"""
NOVA — Audio Recorder with VAD Silence Detection
Records audio from the microphone using sounddevice, uses webrtcvad to
detect voice activity, and auto-stops recording on sustained silence.
"""

import io
import wave
import struct
import threading
import numpy as np
from typing import Callable, Optional
from utils.logger import setup_logger

logger = setup_logger(__name__)


class AudioRecorder:
    """
    Records audio from the microphone with Voice Activity Detection (VAD).
    Auto-stops after configurable silence duration. Returns raw PCM or WAV.
    """

    def __init__(
        self,
        sample_rate: int = 16000,
        channels: int = 1,
        frame_duration_ms: int = 30,
        silence_threshold_sec: float = 1.5,
        max_recording_sec: float = 30.0,
        vad_aggressiveness: int = 2,
        audio_device_index: Optional[int] = None,
    ):
        self.sample_rate = sample_rate
        self.channels = channels
        self.frame_duration_ms = frame_duration_ms
        self.silence_threshold_sec = silence_threshold_sec
        self.max_recording_sec = max_recording_sec
        self.vad_aggressiveness = vad_aggressiveness
        self.audio_device_index = audio_device_index

        # Calculated properties
        self.frame_size = int(sample_rate * frame_duration_ms / 1000)  # samples per frame
        self.bytes_per_frame = self.frame_size * 2  # 16-bit = 2 bytes per sample
        self.max_frames = int(max_recording_sec * 1000 / frame_duration_ms)

        self._vad = None
        self._stop_event = threading.Event()
        self._is_recording = False

    def _ensure_vad(self):
        """Lazily initialize webrtcvad."""
        if self._vad is None:
            try:
                import webrtcvad
                self._vad = webrtcvad.Vad(self.vad_aggressiveness)
                logger.info(f"VAD initialized (aggressiveness={self.vad_aggressiveness})")
            except ImportError:
                logger.warning(
                    "webrtcvad not installed — VAD disabled. "
                    "Install with: pip install webrtcvad"
                )

    def record(
        self,
        on_audio_level: Optional[Callable[[float], None]] = None,
    ) -> bytes:
        """
        Record audio until silence or max duration.

        Args:
            on_audio_level: Optional callback receiving audio level (0.0–1.0)
                            each frame for UI visualization.

        Returns:
            WAV file bytes.
        """
        import sounddevice as sd

        self._ensure_vad()
        self._stop_event.clear()
        self._is_recording = True

        audio_frames = []
        silence_frames = 0
        silence_frame_threshold = int(
            self.silence_threshold_sec * 1000 / self.frame_duration_ms
        )
        speech_detected = False

        logger.info(
            f"🎙️ Recording started "
            f"(rate={self.sample_rate}, silence={self.silence_threshold_sec}s, "
            f"max={self.max_recording_sec}s)"
        )

        try:
            with sd.InputStream(
                samplerate=self.sample_rate,
                channels=self.channels,
                dtype="int16",
                blocksize=self.frame_size,
                device=self.audio_device_index,
            ) as stream:
                for _ in range(self.max_frames):
                    if self._stop_event.is_set():
                        break

                    data, overflowed = stream.read(self.frame_size)
                    if overflowed:
                        logger.debug("Audio buffer overflowed")

                    # Convert to bytes for VAD
                    frame_bytes = data.tobytes()
                    audio_frames.append(frame_bytes)

                    # Calculate audio level for UI
                    if on_audio_level:
                        rms = np.sqrt(np.mean(data.astype(np.float32) ** 2))
                        level = min(1.0, rms / 16000.0)  # normalize
                        on_audio_level(level)

                    # VAD check
                    if self._vad:
                        is_speech = self._vad.is_speech(
                            frame_bytes, self.sample_rate
                        )
                        if is_speech:
                            speech_detected = True
                            silence_frames = 0
                        else:
                            silence_frames += 1

                        # Stop after sustained silence (only if speech was detected)
                        if speech_detected and silence_frames >= silence_frame_threshold:
                            logger.info(
                                f"Silence detected after {silence_frames} frames — stopping"
                            )
                            break
                    else:
                        # No VAD — just record until max duration
                        speech_detected = True

        except Exception as e:
            logger.error(f"Recording error: {e}")
        finally:
            self._is_recording = False

        if not audio_frames:
            logger.warning("No audio captured")
            return b""

        total_sec = len(audio_frames) * self.frame_duration_ms / 1000
        logger.info(
            f"Recording complete: {total_sec:.1f}s, "
            f"{len(audio_frames)} frames, "
            f"speech_detected={speech_detected}"
        )

        return self._frames_to_wav(audio_frames)

    def stop(self):
        """Force stop recording."""
        self._stop_event.set()

    @property
    def is_recording(self) -> bool:
        return self._is_recording

    def _frames_to_wav(self, frames: list[bytes]) -> bytes:
        """Convert raw PCM frames to WAV file bytes."""
        buf = io.BytesIO()
        with wave.open(buf, "wb") as wf:
            wf.setnchannels(self.channels)
            wf.setsampwidth(2)  # 16-bit
            wf.setframerate(self.sample_rate)
            for frame in frames:
                wf.writeframes(frame)
        return buf.getvalue()

    def get_raw_pcm(self, wav_bytes: bytes) -> bytes:
        """Extract raw PCM data from WAV bytes."""
        buf = io.BytesIO(wav_bytes)
        with wave.open(buf, "rb") as wf:
            return wf.readframes(wf.getnframes())
