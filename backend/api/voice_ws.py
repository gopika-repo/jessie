"""
NOVA — Voice WebSocket Endpoint
FastAPI WebSocket that streams voice pipeline events to the Electron frontend
and accepts control commands (trigger, stop, text input).

Events emitted TO frontend:
  { "type": "wake_detected" }
  { "type": "recording_start" }
  { "type": "audio_level", "level": 0.55 }
  { "type": "transcript", "text": "...", "is_final": true/false }
  { "type": "thinking" }
  { "type": "speaking", "text": "..." }
  { "type": "idle" }
  { "type": "error", "message": "..." }

Commands accepted FROM frontend:
  { "action": "trigger" }           — start voice recording manually
  { "action": "stop" }              — stop current recording
  { "action": "text", "text": "…" } — process text command (skip voice)
"""

import json
import asyncio
from typing import Set
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from utils.logger import setup_logger

logger = setup_logger(__name__)

router = APIRouter()

# ── Active WebSocket connections ──────────────────────────────────
_active_connections: Set[WebSocket] = set()
_pipeline = None
_pipeline_lock = asyncio.Lock()


async def _broadcast(event: dict):
    """Send an event to all connected WebSocket clients."""
    if not _active_connections:
        return

    message = json.dumps(event)
    disconnected = set()

    for ws in _active_connections:
        try:
            await ws.send_text(message)
        except Exception:
            disconnected.add(ws)

    _active_connections.difference_update(disconnected)


async def _get_pipeline():
    """Lazily initialize the voice pipeline (singleton)."""
    global _pipeline

    async with _pipeline_lock:
        if _pipeline is None:
            from voice.voice_pipeline import VoicePipeline

            async def process_command(text: str) -> str:
                """Bridge to the NOVA command pipeline."""
                try:
                    from core.pipeline import CommandPipeline
                    
                    pipeline = CommandPipeline()
                    result = await pipeline.process(text)
                    return result.get("response", "I couldn't process that.")
                except Exception as e:
                    logger.error(f"Command pipeline error: {e}")
                    return f"Sorry, something went wrong: {str(e)[:100]}"

            _pipeline = VoicePipeline(
                on_event=_broadcast,
                process_command=process_command,
            )
            await _pipeline.start()

    return _pipeline


@router.websocket("/ws/voice")
async def voice_websocket(websocket: WebSocket):
    """
    WebSocket endpoint for the voice pipeline.

    - On connect: client receives current state events
    - On receive: client sends control commands
    - On disconnect: cleanup
    """
    await websocket.accept()
    _active_connections.add(websocket)
    logger.info(
        f"Voice WS connected "
        f"(total: {len(_active_connections)})"
    )

    # Send initial state
    await websocket.send_text(json.dumps({"type": "idle"}))

    pipeline = await _get_pipeline()

    try:
        while True:
            raw = await websocket.receive_text()

            try:
                msg = json.loads(raw)
            except json.JSONDecodeError:
                await websocket.send_text(json.dumps({
                    "type": "error",
                    "message": "Invalid JSON",
                }))
                continue

            action = msg.get("action", "")

            if action == "trigger":
                # Manual voice trigger (e.g. mic button pressed)
                logger.info("Voice trigger from WebSocket")
                asyncio.create_task(pipeline.trigger())

            elif action == "stop":
                # Stop current recording
                if pipeline._recorder:
                    pipeline._recorder.stop()
                if pipeline._tts:
                    pipeline._tts.cancel()
                await _broadcast({"type": "idle"})

            elif action == "text":
                # Text command (skip voice capture)
                text = msg.get("text", "").strip()
                if text:
                    logger.info(f"Text command from WS: \"{text[:50]}\"")
                    asyncio.create_task(pipeline.process_text(text))
                else:
                    await websocket.send_text(json.dumps({
                        "type": "error",
                        "message": "Empty text",
                    }))

            else:
                await websocket.send_text(json.dumps({
                    "type": "error",
                    "message": f"Unknown action: {action}",
                }))

    except WebSocketDisconnect:
        pass
    except Exception as e:
        logger.error(f"Voice WS error: {e}")
    finally:
        _active_connections.discard(websocket)
        logger.info(
            f"Voice WS disconnected "
            f"(remaining: {len(_active_connections)})"
        )


@router.on_event("shutdown")
async def shutdown_voice():
    """Cleanup on app shutdown."""
    global _pipeline
    if _pipeline:
        await _pipeline.stop()
        _pipeline = None
