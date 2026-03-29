"""
NOVA AI Desktop Assistant — FastAPI Application Entry Point
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from config import settings
from api.routes import commands, memory, health
from api.voice_ws import router as voice_ws_router
from utils.logger import setup_logger

logger = setup_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application startup and shutdown events."""
    logger.info("🚀 NOVA Backend starting up...")
    logger.info(f"   Environment: {settings.NOVA_ENV}")
    logger.info(f"   Ollama: {settings.OLLAMA_HOST}")
    logger.info(f"   ChromaDB: {settings.CHROMA_HOST}:{settings.CHROMA_PORT}")
    # TODO: Initialize services (LLM, STT, TTS, memory, MCP connections)
    yield
    logger.info("🛑 NOVA Backend shutting down...")
    # TODO: Cleanup services


app = FastAPI(
    title="NOVA AI Desktop Assistant",
    description="Jarvis-like AI agent backend — voice commands, intent extraction, action execution",
    version="1.0.0",
    lifespan=lifespan,
)

# ── CORS Middleware ──────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Register Routes ──────────────────────────────────────────
app.include_router(health.router, prefix="/api", tags=["Health"])
app.include_router(commands.router, prefix="/api", tags=["Commands"])
app.include_router(memory.router, prefix="/api", tags=["Memory"])
app.include_router(voice_ws_router, tags=["Voice"])


@app.get("/")
async def root():
    return {
        "name": "NOVA",
        "version": "1.0.0",
        "status": "operational",
    }
