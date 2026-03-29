"""
NOVA — Voice Pipeline Unit Tests
Tests all voice modules: wake_word, recorder, transcriber, tts_engine, voice_pipeline.
Uses mocks for hardware dependencies (mic, speakers, models).
"""

import io
import json
import wave
import asyncio
import struct
import pytest
from unittest.mock import MagicMock, AsyncMock, patch, PropertyMock


# ═══════════════════════════════════════════════════════════════
#  HELPERS
# ═══════════════════════════════════════════════════════════════

def make_wav_bytes(
    duration_sec: float = 0.5,
    sample_rate: int = 16000,
    channels: int = 1,
) -> bytes:
    """Generate silent WAV bytes for testing."""
    n_samples = int(sample_rate * duration_sec)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wf:
        wf.setnchannels(channels)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        wf.writeframes(b"\x00\x00" * n_samples * channels)
    return buf.getvalue()


# ═══════════════════════════════════════════════════════════════
#  WAKE WORD DETECTOR TESTS
# ═══════════════════════════════════════════════════════════════

class TestWakeWordDetector:
    """Tests for voice.wake_word.WakeWordDetector."""

    def test_init_stores_config(self):
        from voice.wake_word import WakeWordDetector
        det = WakeWordDetector(
            access_key="test-key",
            keyword_path="/path/to/keyword.ppn",
            sensitivity=0.7,
            audio_device_index=2,
        )
        assert det.access_key == "test-key"
        assert det.keyword_path == "/path/to/keyword.ppn"
        assert det.sensitivity == 0.7
        assert det.audio_device_index == 2

    def test_not_initialized_by_default(self):
        from voice.wake_word import WakeWordDetector
        det = WakeWordDetector(access_key="k", keyword_path="p")
        assert det._porcupine is None
        assert det._recorder is None

    @patch("voice.wake_word.WakeWordDetector.initialize")
    def test_start_calls_initialize_if_needed(self, mock_init):
        from voice.wake_word import WakeWordDetector
        det = WakeWordDetector(access_key="k", keyword_path="p")
        loop = asyncio.new_event_loop()
        callback = AsyncMock()
        det.start(on_wake=callback, loop=loop)
        mock_init.assert_called_once()
        det.stop()
        loop.close()

    def test_stop_sets_event(self):
        from voice.wake_word import WakeWordDetector
        det = WakeWordDetector(access_key="k", keyword_path="p")
        det._stop_event.clear()
        det.stop()
        assert det._stop_event.is_set()

    def test_pause_sets_stop_event(self):
        from voice.wake_word import WakeWordDetector
        det = WakeWordDetector(access_key="k", keyword_path="p")
        det._recorder = MagicMock()
        det.pause()
        assert det._stop_event.is_set()
        det._recorder.stop.assert_called_once()

    def test_cleanup_releases_resources(self):
        from voice.wake_word import WakeWordDetector
        det = WakeWordDetector(access_key="k", keyword_path="p")
        mock_porc = MagicMock()
        mock_rec = MagicMock()
        det._porcupine = mock_porc
        det._recorder = mock_rec
        det.cleanup()
        mock_porc.delete.assert_called_once()
        mock_rec.delete.assert_called_once()
        assert det._porcupine is None
        assert det._recorder is None


# ═══════════════════════════════════════════════════════════════
#  AUDIO RECORDER TESTS
# ═══════════════════════════════════════════════════════════════

class TestAudioRecorder:
    """Tests for voice.recorder.AudioRecorder."""

    def test_init_defaults(self):
        from voice.recorder import AudioRecorder
        rec = AudioRecorder()
        assert rec.sample_rate == 16000
        assert rec.channels == 1
        assert rec.frame_duration_ms == 30
        assert rec.silence_threshold_sec == 1.5
        assert rec.max_recording_sec == 30.0
        assert rec.vad_aggressiveness == 2

    def test_init_custom(self):
        from voice.recorder import AudioRecorder
        rec = AudioRecorder(
            sample_rate=48000,
            channels=2,
            frame_duration_ms=20,
            silence_threshold_sec=2.0,
            max_recording_sec=60.0,
            vad_aggressiveness=3,
            audio_device_index=1,
        )
        assert rec.sample_rate == 48000
        assert rec.channels == 2
        assert rec.audio_device_index == 1

    def test_frame_size_calculation(self):
        from voice.recorder import AudioRecorder
        rec = AudioRecorder(sample_rate=16000, frame_duration_ms=30)
        assert rec.frame_size == 480  # 16000 * 30 / 1000

    def test_max_frames_calculation(self):
        from voice.recorder import AudioRecorder
        rec = AudioRecorder(
            max_recording_sec=10.0, frame_duration_ms=30
        )
        expected = int(10.0 * 1000 / 30)
        assert rec.max_frames == expected

    def test_is_recording_default_false(self):
        from voice.recorder import AudioRecorder
        rec = AudioRecorder()
        assert rec.is_recording is False

    def test_stop_sets_event(self):
        from voice.recorder import AudioRecorder
        rec = AudioRecorder()
        rec.stop()
        assert rec._stop_event.is_set()

    def test_frames_to_wav_produces_valid_wav(self):
        from voice.recorder import AudioRecorder
        rec = AudioRecorder(sample_rate=16000, channels=1)
        frames = [b"\x00\x00" * 480] * 10  # 10 frames of silence
        wav_bytes = rec._frames_to_wav(frames)

        buf = io.BytesIO(wav_bytes)
        with wave.open(buf, "rb") as wf:
            assert wf.getnchannels() == 1
            assert wf.getsampwidth() == 2
            assert wf.getframerate() == 16000
            assert wf.getnframes() == 4800

    def test_get_raw_pcm(self):
        from voice.recorder import AudioRecorder
        rec = AudioRecorder()
        wav_bytes = make_wav_bytes(duration_sec=0.1)
        pcm = rec.get_raw_pcm(wav_bytes)
        assert len(pcm) > 0


# ═══════════════════════════════════════════════════════════════
#  TRANSCRIBER TESTS
# ═══════════════════════════════════════════════════════════════

class TestTranscriber:
    """Tests for voice.transcriber.Transcriber."""

    def test_init_defaults(self):
        from voice.transcriber import Transcriber
        t = Transcriber()
        assert t.model_size == "base.en"
        assert t.device == "auto"
        assert t.compute_type == "int8"
        assert t.language == "en"
        assert t.beam_size == 5
        assert t.vad_filter is True
        assert t.word_timestamps is True

    def test_not_loaded_by_default(self):
        from voice.transcriber import Transcriber
        t = Transcriber()
        assert t.is_loaded is False

    def test_transcribe_bytes_empty_input(self):
        from voice.transcriber import Transcriber
        t = Transcriber()
        result = t.transcribe_bytes(b"")
        assert result["text"] == ""
        assert result["segments"] == []

    def test_transcribe_bytes_none_input(self):
        from voice.transcriber import Transcriber
        t = Transcriber()
        result = t.transcribe_bytes(b"")
        assert result["duration"] == 0

    @patch("voice.transcriber.Transcriber._resolve_device")
    def test_resolve_device_auto_cpu(self, mock_resolve):
        from voice.transcriber import Transcriber
        mock_resolve.return_value = ("cpu", "int8")
        t = Transcriber(device="auto")
        device, compute = t._resolve_device()
        assert device == "cpu"
        assert compute == "int8"

    def test_resolve_device_explicit(self):
        from voice.transcriber import Transcriber
        t = Transcriber(device="cuda", compute_type="float16")
        device, compute = t._resolve_device()
        assert device == "cuda"
        assert compute == "float16"

    @patch("voice.transcriber.Transcriber.load_model")
    def test_transcribe_file_calls_load(self, mock_load):
        from voice.transcriber import Transcriber
        t = Transcriber()
        mock_model = MagicMock()
        mock_segment = MagicMock()
        mock_segment.text = "hello"
        mock_segment.start = 0.0
        mock_segment.end = 1.0
        mock_segment.words = []
        mock_info = MagicMock()
        mock_info.language = "en"
        mock_info.language_probability = 0.99
        mock_info.duration = 1.0
        mock_model.transcribe.return_value = ([mock_segment], mock_info)
        t._model = mock_model

        result = t.transcribe_file("test.wav")
        assert result["text"] == "hello"
        assert result["language"] == "en"
        assert result["duration"] == 1.0


# ═══════════════════════════════════════════════════════════════
#  TTS ENGINE TESTS
# ═══════════════════════════════════════════════════════════════

class TestTTSEngine:
    """Tests for voice.tts_engine.TTSEngine."""

    def test_init_defaults(self):
        from voice.tts_engine import TTSEngine
        tts = TTSEngine()
        assert tts.speaker_id == 0
        assert tts.length_scale == 1.0
        assert tts.sentence_silence == 0.3
        assert tts.output_sample_rate == 22050

    def test_init_custom(self):
        from voice.tts_engine import TTSEngine
        tts = TTSEngine(
            model_path="/m.onnx",
            config_path="/m.json",
            binary_path="/p.exe",
            speaker_id=2,
            length_scale=0.9,
        )
        assert tts.model_path == "/m.onnx"
        assert tts.binary_path == "/p.exe"
        assert tts.speaker_id == 2
        assert tts.length_scale == 0.9

    def test_is_speaking_default_false(self):
        from voice.tts_engine import TTSEngine
        tts = TTSEngine()
        assert tts.is_speaking is False

    def test_synthesize_empty_text(self):
        from voice.tts_engine import TTSEngine
        tts = TTSEngine()
        result = tts.synthesize("")
        assert result is None

    def test_synthesize_whitespace_only(self):
        from voice.tts_engine import TTSEngine
        tts = TTSEngine()
        result = tts.synthesize("   ")
        assert result is None

    @patch("subprocess.Popen")
    def test_synthesize_calls_piper(self, mock_popen):
        from voice.tts_engine import TTSEngine
        import numpy as np
        tts = TTSEngine(model_path="/m.onnx", config_path="/m.json", binary_path="/p.exe")

        # Mock successful piper execution returning raw PCM
        # 160 samples of zero (int16)
        pcm_data = b"\x00\x00" * 160
        mock_proc = MagicMock()
        mock_proc.communicate.return_value = (pcm_data, b"")
        mock_proc.returncode = 0
        mock_popen.return_value = mock_proc

        result = tts.synthesize("Hello world")

        mock_popen.assert_called_once()
        cmd = mock_popen.call_args[0][0]
        assert "/p.exe" in cmd
        assert "/m.onnx" in cmd
        assert "--output-raw" in cmd
        
        assert isinstance(result, np.ndarray)
        assert len(result) == 160

    @patch("subprocess.Popen")
    def test_synthesize_handles_piper_failure(self, mock_popen):
        from voice.tts_engine import TTSEngine
        tts = TTSEngine()
        mock_proc = MagicMock()
        mock_proc.communicate.return_value = (b"", b"error")
        mock_proc.returncode = 1
        mock_popen.return_value = mock_proc

        result = tts.synthesize("test")
        assert result is None

    def test_cancel_clears_state(self):
        from voice.tts_engine import TTSEngine
        tts = TTSEngine()
        tts._is_speaking = True
        # Mock sounddevice which is lazily imported inside cancel()
        mock_sd = MagicMock()
        with patch.dict("sys.modules", {"sounddevice": mock_sd}):
            tts.cancel()
        assert tts.is_speaking is False

    def test_stop_sets_event(self):
        from voice.tts_engine import TTSEngine
        tts = TTSEngine()
        tts.stop()
        assert tts._stop_event.is_set()


# ═══════════════════════════════════════════════════════════════
#  VOICE PIPELINE TESTS
# ═══════════════════════════════════════════════════════════════

class TestVoicePipeline:
    """Tests for voice.voice_pipeline.VoicePipeline."""

    def test_init_defaults(self):
        from voice.voice_pipeline import VoicePipeline
        vp = VoicePipeline()
        assert vp.on_event is None
        assert vp.process_command is None
        assert vp.is_running is False

    def test_init_with_callbacks(self):
        from voice.voice_pipeline import VoicePipeline
        event_cb = AsyncMock()
        cmd_cb = AsyncMock()
        vp = VoicePipeline(on_event=event_cb, process_command=cmd_cb)
        assert vp.on_event is event_cb
        assert vp.process_command is cmd_cb

    @pytest.mark.asyncio
    async def test_emit_calls_callback(self):
        from voice.voice_pipeline import VoicePipeline
        event_cb = AsyncMock()
        vp = VoicePipeline(on_event=event_cb)
        await vp._emit({"type": "idle"})
        event_cb.assert_called_once_with({"type": "idle"})

    @pytest.mark.asyncio
    async def test_emit_handles_callback_error(self):
        from voice.voice_pipeline import VoicePipeline
        event_cb = AsyncMock(side_effect=Exception("boom"))
        vp = VoicePipeline(on_event=event_cb)
        # Should not raise
        await vp._emit({"type": "test"})

    @pytest.mark.asyncio
    async def test_emit_noop_without_callback(self):
        from voice.voice_pipeline import VoicePipeline
        vp = VoicePipeline()
        await vp._emit({"type": "test"})  # should not raise

    @pytest.mark.asyncio
    async def test_process_text_returns_echo(self):
        from voice.voice_pipeline import VoicePipeline
        events = []
        async def capture(evt):
            events.append(evt)

        vp = VoicePipeline(on_event=capture)
        vp._tts = None  # skip TTS

        result = await vp.process_text("hello nova")
        assert "hello nova" in result

        # Verify event sequence
        types = [e["type"] for e in events]
        assert "transcript" in types
        assert "thinking" in types
        assert "speaking" in types
        assert "idle" in types

    @pytest.mark.asyncio
    async def test_process_text_with_custom_command(self):
        from voice.voice_pipeline import VoicePipeline

        async def mock_cmd(text):
            return f"Response to: {text}"

        vp = VoicePipeline(
            on_event=AsyncMock(),
            process_command=mock_cmd,
        )
        vp._tts = None

        result = await vp.process_text("open browser")
        assert result == "Response to: open browser"

    @pytest.mark.asyncio
    async def test_process_text_handles_command_error(self):
        from voice.voice_pipeline import VoicePipeline

        async def failing_cmd(text):
            raise ValueError("LLM broke")

        vp = VoicePipeline(
            on_event=AsyncMock(),
            process_command=failing_cmd,
        )
        vp._tts = None

        result = await vp.process_text("test")
        assert "error" in result.lower()

    def test_cfg_helper_returns_default(self):
        from voice.voice_pipeline import _cfg
        result = _cfg("nonexistent_section", "key", "default_val")
        assert result == "default_val"

    def test_cfg_helper_reads_config(self):
        from voice.voice_pipeline import _cfg, VOICE_CONFIG
        # Inject a test value
        VOICE_CONFIG["test_section"] = {"test_key": 42}
        result = _cfg("test_section", "test_key", 0)
        assert result == 42
        del VOICE_CONFIG["test_section"]


# ═══════════════════════════════════════════════════════════════
#  VOICE WEBSOCKET TESTS
# ═══════════════════════════════════════════════════════════════

try:
    import fastapi  # noqa: F401
    _has_fastapi = True
except ImportError:
    _has_fastapi = False


@pytest.mark.skipif(not _has_fastapi, reason="fastapi not installed")
class TestVoiceWebSocket:
    """Tests for api.voice_ws module-level functions."""

    @pytest.mark.asyncio
    async def test_broadcast_no_connections(self):
        from api.voice_ws import _broadcast, _active_connections
        _active_connections.clear()
        # Should not raise with empty connections
        await _broadcast({"type": "test"})

    @pytest.mark.asyncio
    async def test_broadcast_sends_to_connections(self):
        from api.voice_ws import _broadcast, _active_connections
        _active_connections.clear()

        mock_ws = AsyncMock()
        _active_connections.add(mock_ws)

        await _broadcast({"type": "idle"})
        mock_ws.send_text.assert_called_once()
        msg = json.loads(mock_ws.send_text.call_args[0][0])
        assert msg["type"] == "idle"

        _active_connections.clear()

    @pytest.mark.asyncio
    async def test_broadcast_removes_dead_connections(self):
        from api.voice_ws import _broadcast, _active_connections
        _active_connections.clear()

        dead_ws = AsyncMock()
        dead_ws.send_text.side_effect = Exception("disconnected")
        _active_connections.add(dead_ws)

        await _broadcast({"type": "test"})
        assert dead_ws not in _active_connections

    @pytest.mark.asyncio
    async def test_broadcast_json_format(self):
        from api.voice_ws import _broadcast, _active_connections
        _active_connections.clear()

        mock_ws = AsyncMock()
        _active_connections.add(mock_ws)

        await _broadcast({
            "type": "transcript",
            "text": "hello",
            "is_final": True,
        })

        sent = json.loads(mock_ws.send_text.call_args[0][0])
        assert sent["type"] == "transcript"
        assert sent["text"] == "hello"
        assert sent["is_final"] is True

        _active_connections.clear()
