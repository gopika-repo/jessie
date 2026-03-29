"""
NOVA — ActionDispatcher Tests
Tests intent routing logic with mocked MCP clients.
"""

import os
import sys
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from core.action_dispatcher import ActionDispatcher


class TestActionDispatcherInit:
    def test_init_has_empty_mcp_clients(self):
        dispatcher = ActionDispatcher()
        assert dispatcher.mcp_clients == {}


class TestActionDispatcherChat:
    @pytest.mark.asyncio
    async def test_chat_intent_returns_success(self):
        """Chat intents should return the response directly without MCP routing."""
        dispatcher = ActionDispatcher()
        intent = {
            "intent": "chat",
            "action": "respond",
            "parameters": {},
            "response": "Hello there!",
        }
        result = await dispatcher.dispatch(intent)
        assert result["status"] == "success"
        assert result["action"] == "chat"
        assert result["response"] == "Hello there!"

    @pytest.mark.asyncio
    async def test_chat_intent_default_response(self):
        """Chat intent without explicit response should use default."""
        dispatcher = ActionDispatcher()
        intent = {"intent": "chat", "action": "", "parameters": {}}
        result = await dispatcher.dispatch(intent)
        assert result["response"] == "I'm here to help!"


class TestActionDispatcherUnknownIntent:
    @pytest.mark.asyncio
    async def test_unknown_category_returns_not_implemented(self):
        """Unknown intent categories should return not_implemented."""
        dispatcher = ActionDispatcher()
        intent = {
            "intent": "browser",
            "action": "open_url",
            "parameters": {"url": "https://google.com"},
        }
        result = await dispatcher.dispatch(intent)
        assert result["status"] == "not_implemented"
        assert "browser.open_url" in result["action"]

    @pytest.mark.asyncio
    async def test_not_implemented_response_message(self):
        dispatcher = ActionDispatcher()
        intent = {
            "intent": "whatsapp",
            "action": "send_message",
            "parameters": {"to": "John"},
        }
        result = await dispatcher.dispatch(intent)
        assert "send_message" in result["response"]
        assert "whatsapp" in result["response"]


class TestActionDispatcherEdgeCases:
    @pytest.mark.asyncio
    async def test_missing_intent_key_defaults_to_chat(self):
        """If 'intent' key is missing, should default to 'chat'."""
        dispatcher = ActionDispatcher()
        intent = {"action": "hello", "parameters": {}}
        result = await dispatcher.dispatch(intent)
        assert result["action"] == "chat"
        assert result["status"] == "success"

    @pytest.mark.asyncio
    async def test_missing_action_key(self):
        """Missing action key should default to empty string."""
        dispatcher = ActionDispatcher()
        intent = {"intent": "files", "parameters": {}}
        result = await dispatcher.dispatch(intent)
        assert result["status"] == "not_implemented"

    @pytest.mark.asyncio
    async def test_missing_parameters_key(self):
        """Missing parameters should default to empty dict."""
        dispatcher = ActionDispatcher()
        intent = {"intent": "system", "action": "shutdown"}
        result = await dispatcher.dispatch(intent)
        assert result["status"] == "not_implemented"

    @pytest.mark.asyncio
    async def test_empty_intent_dict(self):
        """Completely empty intent should be handled gracefully."""
        dispatcher = ActionDispatcher()
        result = await dispatcher.dispatch({})
        assert result["status"] == "success"
        assert result["action"] == "chat"
