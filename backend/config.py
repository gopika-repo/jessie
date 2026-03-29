"""
NOVA — Application Configuration (Pydantic BaseSettings)
"""

from pydantic_settings import BaseSettings
from pydantic import Field
from pathlib import Path


class Settings(BaseSettings):
    """Centralized configuration loaded from .env and environment variables."""

    # General
    NOVA_ENV: str = Field(default="development")
    LOG_LEVEL: str = Field(default="debug")

    # Ollama (LLM)
    OLLAMA_HOST: str = Field(default="http://localhost:11434")
    OLLAMA_MODEL: str = Field(default="llama3.3")
    OLLAMA_TIMEOUT: int = Field(default=120)

    # ChromaDB
    CHROMA_HOST: str = Field(default="localhost")
    CHROMA_PORT: int = Field(default=8001)
    CHROMA_COLLECTION: str = Field(default="nova_memory")

    # Faster-Whisper (STT)
    WHISPER_MODEL_SIZE: str = Field(default="base.en")
    WHISPER_DEVICE: str = Field(default="auto")
    WHISPER_COMPUTE_TYPE: str = Field(default="int8")

    # Piper TTS
    PIPER_MODEL_PATH: str = Field(default="./models/piper/en_US-lessac-medium.onnx")
    PIPER_CONFIG_PATH: str = Field(default="./models/piper/en_US-lessac-medium.onnx.json")
    PIPER_BIN_PATH: str = Field(default="./models/piper/piper/piper.exe")
    PIPER_SPEAKER_ID: int = Field(default=0)

    # Porcupine Wake Word
    PORCUPINE_ACCESS_KEY: str = Field(default="")
    PORCUPINE_KEYWORD_PATH: str = Field(default="./models/porcupine/hey-nova.ppn")

    # Backend Server
    BACKEND_HOST: str = Field(default="0.0.0.0")
    BACKEND_PORT: int = Field(default=8000)

    # MCP Server Ports
    MCP_BROWSER_PORT: int = Field(default=8001)
    MCP_WHATSAPP_PORT: int = Field(default=8002)
    MCP_NOTES_PORT: int = Field(default=8003)
    MCP_FILES_PORT: int = Field(default=8004)
    MCP_SYSTEM_PORT: int = Field(default=8005)
    MCP_MEMORY_PORT: int = Field(default=8006)

    # SQLite
    SQLITE_DB_PATH: str = Field(default="./memory/sqlite/nova.db")

    model_config = {
        "env_file": "../.env",
        "env_file_encoding": "utf-8",
        "case_sensitive": True,
    }


settings = Settings()
