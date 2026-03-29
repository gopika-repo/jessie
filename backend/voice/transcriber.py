"""
NOVA — Transcription Module (Faster-Whisper)
Loads the model once, transcribes audio with word-level timestamps.
Supports both file and in-memory WAV bytes.
"""

import io
import tempfile
import os
from typing import Optional
from utils.logger import setup_logger

logger = setup_logger(__name__)


class Transcriber:
    """
    Speech-to-text using Faster-Whisper. Model is loaded once and cached.
    Supports GPU (CUDA) with automatic fallback to CPU.
    """

    def __init__(
        self,
        model_size: str = "base.en",
        device: str = "auto",
        compute_type: str = "int8",
        language: str = "en",
        beam_size: int = 5,
        vad_filter: bool = True,
        word_timestamps: bool = True,
    ):
        self.model_size = model_size
        self.device = device
        self.compute_type = compute_type
        self.language = language
        self.beam_size = beam_size
        self.vad_filter = vad_filter
        self.word_timestamps = word_timestamps

        self._model = None

    def _resolve_device(self) -> tuple[str, str]:
        """Determine the best device and compute type."""
        if self.device != "auto":
            return self.device, self.compute_type

        try:
            import torch
            if torch.cuda.is_available():
                logger.info("CUDA available — using GPU for transcription")
                return "cuda", "float16"
        except ImportError:
            pass

        logger.info("Using CPU for transcription")
        return "cpu", "int8"

    def load_model(self):
        """Load the Faster-Whisper model (cached after first call)."""
        if self._model is not None:
            return

        try:
            from faster_whisper import WhisperModel

            device, compute_type = self._resolve_device()
            logger.info(
                f"Loading Whisper model: {self.model_size} "
                f"(device={device}, compute={compute_type})"
            )
            self._model = WhisperModel(
                self.model_size,
                device=device,
                compute_type=compute_type,
            )
            logger.info(f"✅ Whisper model loaded: {self.model_size}")

        except ImportError:
            logger.error(
                "faster-whisper not installed. "
                "Install with: pip install faster-whisper"
            )
            raise
        except Exception as e:
            logger.error(f"Failed to load Whisper model: {e}")
            raise

    def transcribe_file(self, audio_path: str) -> dict:
        """
        Transcribe an audio file.

        Args:
            audio_path: Path to the audio file (WAV, MP3, etc.)

        Returns:
            dict with keys: text, segments, language, duration
        """
        self.load_model()

        segments, info = self._model.transcribe(
            audio_path,
            language=self.language,
            beam_size=self.beam_size,
            vad_filter=self.vad_filter,
            word_timestamps=self.word_timestamps,
        )

        result_segments = []
        full_text_parts = []

        for segment in segments:
            seg_data = {
                "start": round(segment.start, 2),
                "end": round(segment.end, 2),
                "text": segment.text.strip(),
            }
            if self.word_timestamps and segment.words:
                seg_data["words"] = [
                    {
                        "word": w.word.strip(),
                        "start": round(w.start, 2),
                        "end": round(w.end, 2),
                        "probability": round(w.probability, 3),
                    }
                    for w in segment.words
                ]
            result_segments.append(seg_data)
            full_text_parts.append(segment.text.strip())

        full_text = " ".join(full_text_parts)
        logger.info(
            f"Transcription: [{info.language}] {info.duration:.1f}s → "
            f'"{full_text[:80]}{"…" if len(full_text) > 80 else ""}"'
        )

        return {
            "text": full_text,
            "segments": result_segments,
            "language": info.language,
            "language_probability": round(info.language_probability, 3),
            "duration": round(info.duration, 2),
        }

    def transcribe_bytes(self, wav_bytes: bytes) -> dict:
        """
        Transcribe in-memory WAV bytes.
        Writes to a temp file (Whisper requires file path), then cleans up.

        Args:
            wav_bytes: WAV audio data.

        Returns:
            Same dict format as transcribe_file.
        """
        if not wav_bytes:
            return {"text": "", "segments": [], "language": "", "duration": 0}

        tmp_path = None
        try:
            with tempfile.NamedTemporaryFile(
                suffix=".wav", delete=False
            ) as tmp:
                tmp.write(wav_bytes)
                tmp_path = tmp.name

            return self.transcribe_file(tmp_path)
        finally:
            if tmp_path and os.path.exists(tmp_path):
                os.unlink(tmp_path)

    def transcribe_streaming(self, wav_bytes: bytes):
        """
        Generator that yields partial transcription results as segments
        are produced by the model.

        Yields:
            dict with keys: text (cumulative), segment, is_final
        """
        if not wav_bytes:
            return

        self.load_model()
        tmp_path = None
        try:
            with tempfile.NamedTemporaryFile(
                suffix=".wav", delete=False
            ) as tmp:
                tmp.write(wav_bytes)
                tmp_path = tmp.name

            segments, info = self._model.transcribe(
                tmp_path,
                language=self.language,
                beam_size=self.beam_size,
                vad_filter=self.vad_filter,
                word_timestamps=self.word_timestamps,
            )

            cumulative = []
            for segment in segments:
                cumulative.append(segment.text.strip())
                yield {
                    "text": " ".join(cumulative),
                    "segment": {
                        "start": round(segment.start, 2),
                        "end": round(segment.end, 2),
                        "text": segment.text.strip(),
                    },
                    "is_final": False,
                }

            # Final result
            if cumulative:
                yield {
                    "text": " ".join(cumulative),
                    "segment": None,
                    "is_final": True,
                }
        finally:
            if tmp_path and os.path.exists(tmp_path):
                os.unlink(tmp_path)

    @property
    def is_loaded(self) -> bool:
        return self._model is not None
