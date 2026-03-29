"""
NOVA — LLMService Tests
Tests Ollama integration with mocked HTTP calls.
"""

import os
import sys
import json
import pytest
from unittest.mock import AsyncMock, patch, MagicMock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


class TestLLMServiceChat:
    @pytest.mark.asyncio
    async def test_chat_sends_correct_payload(self):
        """chat() should POST to /api/chat with correct model and messages."""
        with patch("services.llm_service.httpx.AsyncClient") as MockClient:
            mock_response = MagicMock()
            mock_response.json.return_value = {
                "message": {"content": '{"response": "Hi!"}'}
            }
            mock_response.raise_for_status = MagicMock()

            mock_client_instance = AsyncMock()
            mock_client_instance.post.return_value = mock_response
            mock_client_instance.__aenter__ = AsyncMock(return_value=mock_client_instance)
            mock_client_instance.__aexit__ = AsyncMock(return_value=False)
            MockClient.return_value = mock_client_instance

            from services.llm_service import LLMService

            llm = LLMService()
            messages = [{"role": "user", "content": "hello"}]
            result = await llm.chat(messages)

            mock_client_instance.post.assert_called_once()
            call_args = mock_client_instance.post.call_args
            assert "/api/chat" in call_args[0][0]
            payload = call_args[1]["json"]
            assert payload["model"] == llm.model
            assert payload["messages"] == messages
            assert payload["stream"] is False

    @pytest.mark.asyncio
    async def test_chat_json_mode_sets_format(self):
        """json_mode=True should set format='json' in payload."""
        with patch("services.llm_service.httpx.AsyncClient") as MockClient:
            mock_response = MagicMock()
            mock_response.json.return_value = {
                "message": {"content": '{"intent": "chat"}'}
            }
            mock_response.raise_for_status = MagicMock()

            mock_client_instance = AsyncMock()
            mock_client_instance.post.return_value = mock_response
            mock_client_instance.__aenter__ = AsyncMock(return_value=mock_client_instance)
            mock_client_instance.__aexit__ = AsyncMock(return_value=False)
            MockClient.return_value = mock_client_instance

            from services.llm_service import LLMService

            llm = LLMService()
            result = await llm.chat([{"role": "user", "content": "hi"}], json_mode=True)

            payload = mock_client_instance.post.call_args[1]["json"]
            assert payload["format"] == "json"
            assert result == {"intent": "chat"}

    @pytest.mark.asyncio
    async def test_chat_json_mode_handles_invalid_json(self):
        """Malformed JSON response should return a fallback dict."""
        with patch("services.llm_service.httpx.AsyncClient") as MockClient:
            mock_response = MagicMock()
            mock_response.json.return_value = {
                "message": {"content": "not valid json {{{"}
            }
            mock_response.raise_for_status = MagicMock()

            mock_client_instance = AsyncMock()
            mock_client_instance.post.return_value = mock_response
            mock_client_instance.__aenter__ = AsyncMock(return_value=mock_client_instance)
            mock_client_instance.__aexit__ = AsyncMock(return_value=False)
            MockClient.return_value = mock_client_instance

            from services.llm_service import LLMService

            llm = LLMService()
            result = await llm.chat([{"role": "user", "content": "hi"}], json_mode=True)

            assert "response" in result

    @pytest.mark.asyncio
    async def test_chat_non_json_mode_returns_response_dict(self):
        """Non-JSON mode should return {"response": content}."""
        with patch("services.llm_service.httpx.AsyncClient") as MockClient:
            mock_response = MagicMock()
            mock_response.json.return_value = {
                "message": {"content": "Hello there!"}
            }
            mock_response.raise_for_status = MagicMock()

            mock_client_instance = AsyncMock()
            mock_client_instance.post.return_value = mock_response
            mock_client_instance.__aenter__ = AsyncMock(return_value=mock_client_instance)
            mock_client_instance.__aexit__ = AsyncMock(return_value=False)
            MockClient.return_value = mock_client_instance

            from services.llm_service import LLMService

            llm = LLMService()
            result = await llm.chat([{"role": "user", "content": "hi"}])

            assert result == {"response": "Hello there!"}

    @pytest.mark.asyncio
    async def test_chat_includes_temperature(self):
        """Temperature should be passed in options."""
        with patch("services.llm_service.httpx.AsyncClient") as MockClient:
            mock_response = MagicMock()
            mock_response.json.return_value = {"message": {"content": "ok"}}
            mock_response.raise_for_status = MagicMock()

            mock_client_instance = AsyncMock()
            mock_client_instance.post.return_value = mock_response
            mock_client_instance.__aenter__ = AsyncMock(return_value=mock_client_instance)
            mock_client_instance.__aexit__ = AsyncMock(return_value=False)
            MockClient.return_value = mock_client_instance

            from services.llm_service import LLMService

            llm = LLMService()
            await llm.chat([{"role": "user", "content": "hi"}], temperature=0.2)

            payload = mock_client_instance.post.call_args[1]["json"]
            assert payload["options"]["temperature"] == 0.2


class TestLLMServiceGenerate:
    @pytest.mark.asyncio
    async def test_generate_sends_correct_payload(self):
        """generate() should POST to /api/generate."""
        with patch("services.llm_service.httpx.AsyncClient") as MockClient:
            mock_response = MagicMock()
            mock_response.json.return_value = {"response": "Generated text here"}
            mock_response.raise_for_status = MagicMock()

            mock_client_instance = AsyncMock()
            mock_client_instance.post.return_value = mock_response
            mock_client_instance.__aenter__ = AsyncMock(return_value=mock_client_instance)
            mock_client_instance.__aexit__ = AsyncMock(return_value=False)
            MockClient.return_value = mock_client_instance

            from services.llm_service import LLMService

            llm = LLMService()
            result = await llm.generate("Write a poem")

            mock_client_instance.post.assert_called_once()
            call_args = mock_client_instance.post.call_args
            assert "/api/generate" in call_args[0][0]
            assert result == "Generated text here"

    @pytest.mark.asyncio
    async def test_generate_empty_response(self):
        """Missing response key should return empty string."""
        with patch("services.llm_service.httpx.AsyncClient") as MockClient:
            mock_response = MagicMock()
            mock_response.json.return_value = {}
            mock_response.raise_for_status = MagicMock()

            mock_client_instance = AsyncMock()
            mock_client_instance.post.return_value = mock_response
            mock_client_instance.__aenter__ = AsyncMock(return_value=mock_client_instance)
            mock_client_instance.__aexit__ = AsyncMock(return_value=False)
            MockClient.return_value = mock_client_instance

            from services.llm_service import LLMService

            llm = LLMService()
            result = await llm.generate("test")

            assert result == ""
