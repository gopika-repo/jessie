"""
NOVA — Command Processing Routes
Handles text/voice command submission and WebSocket streaming.
"""

from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from pydantic import BaseModel
from typing import Optional

from core.pipeline import CommandPipeline
from utils.logger import setup_logger

router = APIRouter()
logger = setup_logger(__name__)
pipeline = CommandPipeline()


class CommandRequest(BaseModel):
    """Incoming command from the frontend."""
    text: str
    source: str = "text"  # "text" | "voice"
    context: Optional[dict] = None


class CommandResponse(BaseModel):
    """Response sent back to the frontend."""
    text: str
    action_taken: Optional[str] = None
    status: str = "success"
    metadata: Optional[dict] = None


@router.post("/command", response_model=CommandResponse)
async def process_command(request: CommandRequest):
    """Process a text or voice command through the intent → action pipeline."""
    logger.info(f"Received command: {request.text} (source: {request.source})")

    result = await pipeline.process(request.text, request.context)

    return CommandResponse(
        text=result.get("response", "Done."),
        action_taken=result.get("action"),
        status=result.get("status", "success"),
        metadata=result.get("metadata"),
    )


@router.websocket("/ws/stream")
async def websocket_stream(websocket: WebSocket):
    """WebSocket endpoint for real-time bidirectional communication."""
    await websocket.accept()
    logger.info("WebSocket client connected")

    try:
        while True:
            data = await websocket.receive_json()
            msg_type = data.get("type", "command")

            if msg_type == "command":
                result = await pipeline.process(data.get("text", ""), data.get("context"))
                await websocket.send_json({
                    "type": "response",
                    "payload": result,
                })
            elif msg_type == "ping":
                await websocket.send_json({"type": "pong"})

    except WebSocketDisconnect:
        logger.info("WebSocket client disconnected")
