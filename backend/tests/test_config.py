"""
NOVA — Configuration Tests
Validates Settings defaults and environment variable overrides.
"""

import os
import sys
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


class TestSettings:
    """Test the Settings model from config.py."""

    def _make_settings(self, **env_overrides):
        """Create a fresh Settings instance with optional env overrides."""
        # Clear any cached module to force re-import
        env = {
            "NOVA_ENV": "test",
            "PORCUPINE_ACCESS_KEY": "",
            **env_overrides,
        }
        for k, v in env.items():
            os.environ[k] = str(v)

        # Re-import to get fresh settings
        from pydantic_settings import BaseSettings
        from pydantic import Field
        from config import Settings

        return Settings()

    def test_default_nova_env(self):
        """NOVA_ENV defaults to 'development' (we override to 'test')."""
        s = self._make_settings()
        assert s.NOVA_ENV == "test"

    def test_default_ollama_host(self):
        s = self._make_settings()
        assert s.OLLAMA_HOST == "http://localhost:11434"

    def test_default_ollama_model(self):
        s = self._make_settings()
        assert s.OLLAMA_MODEL == "llama3.2"

    def test_default_ollama_timeout(self):
        s = self._make_settings()
        assert s.OLLAMA_TIMEOUT == 120

    def test_default_chroma(self):
        s = self._make_settings()
        assert s.CHROMA_HOST == "localhost"
        assert s.CHROMA_PORT == 8001
        assert s.CHROMA_COLLECTION == "nova_memory"

    def test_default_whisper(self):
        s = self._make_settings()
        assert s.WHISPER_MODEL_SIZE == "base.en"
        assert s.WHISPER_DEVICE == "auto"
        assert s.WHISPER_COMPUTE_TYPE == "int8"

    def test_default_backend_server(self):
        s = self._make_settings()
        assert s.BACKEND_HOST == "0.0.0.0"
        assert s.BACKEND_PORT == 8000

    def test_default_mcp_ports(self):
        s = self._make_settings()
        assert s.MCP_BROWSER_PORT == 9001
        assert s.MCP_WHATSAPP_PORT == 9002
        assert s.MCP_NOTES_PORT == 9003
        assert s.MCP_FILES_PORT == 9004
        assert s.MCP_SYSTEM_PORT == 9005
        assert s.MCP_CALENDAR_PORT == 9006

    def test_env_override_ollama_model(self):
        """Environment variable should override the default."""
        s = self._make_settings(OLLAMA_MODEL="mistral")
        assert s.OLLAMA_MODEL == "mistral"

    def test_env_override_backend_port(self):
        s = self._make_settings(BACKEND_PORT="9999")
        assert s.BACKEND_PORT == 9999

    def test_env_override_chroma_port(self):
        s = self._make_settings(CHROMA_PORT="5050")
        assert s.CHROMA_PORT == 5050

    def test_env_override_log_level(self):
        s = self._make_settings(LOG_LEVEL="warning")
        assert s.LOG_LEVEL == "warning"
