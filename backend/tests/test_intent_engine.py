"""
NOVA — IntentEngine Tests
Tests intent extraction with a mocked LLM service.
"""

import os
import sys
import pytest
from unittest.mock import AsyncMock, patch, MagicMock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


class TestIntentEngineExtract:
    @pytest.mark.asyncio
    async def test_extract_calls_llm_with_system_prompt(self):
        """The system prompt should always be the first message."""
        with patch("core.intent_engine.LLMService") as MockLLM:
            mock_llm = AsyncMock()
            mock_llm.chat.return_value = {
                "intent": "chat",
                "action": "respond",
                "parameters": {},
                "response": "Hello!",
            }
            MockLLM.return_value = mock_llm

            from core.intent_engine import IntentEngine

            engine = IntentEngine()
            engine.llm = mock_llm

            result = await engine.extract("hello")

            mock_llm.chat.assert_called_once()
            call_args = mock_llm.chat.call_args
            messages = call_args[0][0]
            assert messages[0]["role"] == "system"
            assert "intent" in messages[0]["content"].lower()

    @pytest.mark.asyncio
    async def test_extract_sends_user_text_as_last_message(self):
        """The user's text should be the last message."""
        with patch("core.intent_engine.LLMService") as MockLLM:
            mock_llm = AsyncMock()
            mock_llm.chat.return_value = {"intent": "chat", "action": "respond", "parameters": {}, "response": "Hi!"}
            MockLLM.return_value = mock_llm

            from core.intent_engine import IntentEngine

            engine = IntentEngine()
            engine.llm = mock_llm

            await engine.extract("open Google")

            messages = mock_llm.chat.call_args[0][0]
            assert messages[-1]["role"] == "user"
            assert messages[-1]["content"] == "open Google"

    @pytest.mark.asyncio
    async def test_extract_with_context_adds_context_message(self):
        """When context is provided, it should be injected as a message."""
        with patch("core.intent_engine.LLMService") as MockLLM:
            mock_llm = AsyncMock()
            mock_llm.chat.return_value = {"intent": "browser", "action": "open_url", "parameters": {}, "response": ""}
            MockLLM.return_value = mock_llm

            from core.intent_engine import IntentEngine

            engine = IntentEngine()
            engine.llm = mock_llm

            context = {"history": [{"user": "hi"}]}
            await engine.extract("open Google", context=context)

            messages = mock_llm.chat.call_args[0][0]
            # Should have 3 messages: system, context, user
            assert len(messages) == 3
            assert "Context" in messages[1]["content"]

    @pytest.mark.asyncio
    async def test_extract_without_context_has_two_messages(self):
        """Without context, should have only system + user messages."""
        with patch("core.intent_engine.LLMService") as MockLLM:
            mock_llm = AsyncMock()
            mock_llm.chat.return_value = {"intent": "chat", "action": "", "parameters": {}, "response": ""}
            MockLLM.return_value = mock_llm

            from core.intent_engine import IntentEngine

            engine = IntentEngine()
            engine.llm = mock_llm

            await engine.extract("hello")

            messages = mock_llm.chat.call_args[0][0]
            assert len(messages) == 2

    @pytest.mark.asyncio
    async def test_extract_uses_json_mode(self):
        """LLM should be called with json_mode=True."""
        with patch("core.intent_engine.LLMService") as MockLLM:
            mock_llm = AsyncMock()
            mock_llm.chat.return_value = {"intent": "chat", "action": "", "parameters": {}, "response": ""}
            MockLLM.return_value = mock_llm

            from core.intent_engine import IntentEngine

            engine = IntentEngine()
            engine.llm = mock_llm

            await engine.extract("hello")

            call_kwargs = mock_llm.chat.call_args[1]
            assert call_kwargs.get("json_mode") is True

    @pytest.mark.asyncio
    async def test_extract_returns_llm_result(self):
        """The result from the LLM should be returned as-is."""
        with patch("core.intent_engine.LLMService") as MockLLM:
            expected = {
                "intent": "browser",
                "action": "open_url",
                "parameters": {"url": "https://example.com"},
                "response": "Opening example.com",
            }
            mock_llm = AsyncMock()
            mock_llm.chat.return_value = expected
            MockLLM.return_value = mock_llm

            from core.intent_engine import IntentEngine

            engine = IntentEngine()
            engine.llm = mock_llm

            result = await engine.extract("open example.com")
            assert result == expected
