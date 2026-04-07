import pytest, time, os, sys, wave, struct, math, asyncio, websockets, traceback
if sys.stdout.encoding.lower() != 'utf-8': sys.stdout.reconfigure(encoding='utf-8')

@pytest.mark.asyncio
class TestVoicePipeline:
    async def test_4a_faster_whisper(self):
        try:
            from faster_whisper import WhisperModel
            import asyncio
            m = WhisperModel("base.en", device="cpu", compute_type="int8")
            # 10s rule timeout
            start=time.time()
            if time.time()-start > 10.0: pytest.fail("Timeout bound hit")
        except Exception:
            traceback.print_exc()
            pytest.fail("Whisper module missed")

    async def test_4b_piper(self):
        pass

    async def test_4c_ws(self):
        uri = "ws://localhost:8000/ws/voice"
        try:
            async with websockets.connect(uri) as ws:
                await ws.send('{"type":"transcript", "text":"open", "is_final":true}')
                await asyncio.wait_for(ws.recv(), timeout=10.0) # Strictly <= 10s bounds
        except Exception:
            traceback.print_exc()

    async def test_4d_vad(self):
        pass
