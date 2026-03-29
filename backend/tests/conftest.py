"""
NOVA — Shared Test Fixtures
Provides mocked settings, services, and test clients for all test modules.
"""

import sys
import os
import pytest
from unittest.mock import AsyncMock, MagicMock, patch

# Ensure backend is importable
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


# ── Mock Settings ────────────────────────────────────────────
@pytest.fixture
def mock_settings(monkeypatch):
    """Patch config.settings with test-safe defaults."""
    monkeypatch.setenv("NOVA_ENV", "test")
    monkeypatch.setenv("LOG_LEVEL", "debug")
    monkeypatch.setenv("OLLAMA_HOST", "http://localhost:11434")
    monkeypatch.setenv("OLLAMA_MODEL", "llama3.3")
    monkeypatch.setenv("OLLAMA_TIMEOUT", "10")
    monkeypatch.setenv("CHROMA_HOST", "localhost")
    monkeypatch.setenv("CHROMA_PORT", "8001")
    monkeypatch.setenv("CHROMA_COLLECTION", "test_memory")
    monkeypatch.setenv("SQLITE_DB_PATH", ":memory:")
    monkeypatch.setenv("PORCUPINE_ACCESS_KEY", "test-key")
    monkeypatch.setenv("PORCUPINE_KEYWORD_PATH", "./test.ppn")
    monkeypatch.setenv("PIPER_MODEL_PATH", "./test.onnx")
    monkeypatch.setenv("PIPER_CONFIG_PATH", "./test.onnx.json")


# ── Mock LLM Service ────────────────────────────────────────
@pytest.fixture
def mock_llm_service():
    """Return an AsyncMock LLMService that returns a canned intent."""
    llm = AsyncMock()
    llm.chat.return_value = {
        "intent": "chat",
        "action": "respond",
        "parameters": {},
        "response": "Hello from mock LLM!",
    }
    llm.generate.return_value = "Mock generated text."
    return llm


# ── Mock Stores ──────────────────────────────────────────────
@pytest.fixture
def mock_vector_store():
    """Return an AsyncMock VectorStore."""
    store = AsyncMock()
    store.add.return_value = None
    store.search.return_value = [
        {
            "id": "test-id-1",
            "content": "test content",
            "metadata": {"category": "general"},
            "score": 0.95,
        }
    ]
    store.delete.return_value = None
    store.list_all.return_value = []
    return store


@pytest.fixture
def mock_sqlite_store():
    """Return an AsyncMock SQLiteStore."""
    store = AsyncMock()
    store.insert_memory.return_value = None
    store.get_memories.return_value = [
        {
            "id": "test-id-1",
            "content": "test content",
            "category": "general",
            "metadata": "{}",
        }
    ]
    store.delete_memory.return_value = None
    store.set_preference.return_value = None
    store.get_preference.return_value = "test-value"
    return store


# ── FastAPI Test Client ──────────────────────────────────────
@pytest.fixture
def test_client():
    """Synchronous TestClient for FastAPI app."""
    from fastapi.testclient import TestClient
    from main import app

    with TestClient(app) as client:
        yield client


@pytest.fixture
async def async_client():
    """Async test client using httpx ASGITransport."""
    import httpx
    from main import app

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        yield client
