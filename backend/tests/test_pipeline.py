"""
NOVA — CommandPipeline Tests
Tests the full pipeline orchestration with all dependencies mocked.
"""

import os
import sys
import pytest
from unittest.mock import AsyncMock, patch, MagicMock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


class TestCommandPipelineProcess:
    def _create_pipeline_with_mocks(self):
        """Create a CommandPipeline with all deps mocked."""
        from core.pipeline import CommandPipeline

        pipeline = CommandPipeline()

        # Mock all components
        pipeline.intent_engine = AsyncMock()
        pipeline.dispatcher = AsyncMock()
        pipeline.context = MagicMock()
        pipeline.memory = AsyncMock()

        # Default return values
        pipeline.intent_engine.extract.return_value = {
            "intent": "chat",
            "action": "respond",
            "parameters": {},
            "response": "Hello!",
        }
        pipeline.dispatcher.dispatch.return_value = {
            "status": "success",
            "action": "chat",
            "response": "Hello!",
        }
        pipeline.context.build.return_value = {"history": [], "session": {}}
        pipeline.memory.add.return_value = "mock-memory-id"

        return pipeline

    @pytest.mark.asyncio
    async def test_process_happy_path(self):
        """Full pipeline should return a successful result."""
        pipeline = self._create_pipeline_with_mocks()
        result = await pipeline.process("hello")

        assert result["status"] == "success"
        assert result["response"] == "Hello!"

    @pytest.mark.asyncio
    async def test_process_calls_context_build(self):
        """Pipeline should build context first."""
        pipeline = self._create_pipeline_with_mocks()
        await pipeline.process("hello")

        pipeline.context.build.assert_called_once_with("hello", None)

    @pytest.mark.asyncio
    async def test_process_calls_intent_engine(self):
        """Pipeline should extract intent."""
        pipeline = self._create_pipeline_with_mocks()
        await pipeline.process("hello")

        pipeline.intent_engine.extract.assert_called_once()

    @pytest.mark.asyncio
    async def test_process_calls_dispatcher(self):
        """Pipeline should dispatch the extracted intent."""
        pipeline = self._create_pipeline_with_mocks()
        await pipeline.process("hello")

        pipeline.dispatcher.dispatch.assert_called_once()
        dispatched_intent = pipeline.dispatcher.dispatch.call_args[0][0]
        assert dispatched_intent["intent"] == "chat"

    @pytest.mark.asyncio
    async def test_process_stores_in_memory(self):
        """Pipeline should store the interaction in memory."""
        pipeline = self._create_pipeline_with_mocks()
        await pipeline.process("hello")

        pipeline.memory.add.assert_called_once()
        call_kwargs = pipeline.memory.add.call_args[1]
        assert "hello" in call_kwargs["content"]
        assert call_kwargs["category"] == "interaction"

    @pytest.mark.asyncio
    async def test_process_updates_context(self):
        """Pipeline should update context after processing."""
        pipeline = self._create_pipeline_with_mocks()
        await pipeline.process("hello")

        pipeline.context.update.assert_called_once()
        update_args = pipeline.context.update.call_args[0]
        assert update_args[0] == "hello"

    @pytest.mark.asyncio
    async def test_process_with_extra_context(self):
        """Extra context should be passed through to context.build()."""
        pipeline = self._create_pipeline_with_mocks()
        ctx = {"mood": "happy"}
        await pipeline.process("hello", context=ctx)

        pipeline.context.build.assert_called_once_with("hello", ctx)


class TestCommandPipelineErrorHandling:
    @pytest.mark.asyncio
    async def test_process_catches_intent_error(self):
        """Pipeline should catch errors and return an error dict."""
        from core.pipeline import CommandPipeline

        pipeline = CommandPipeline()
        pipeline.intent_engine = AsyncMock()
        pipeline.dispatcher = AsyncMock()
        pipeline.context = MagicMock()
        pipeline.memory = AsyncMock()

        pipeline.context.build.return_value = {}
        pipeline.intent_engine.extract.side_effect = RuntimeError("LLM is down")

        result = await pipeline.process("hello")

        assert result["status"] == "error"
        assert "LLM is down" in result["response"]
        assert "LLM is down" in result["error"]

    @pytest.mark.asyncio
    async def test_process_catches_dispatch_error(self):
        """Dispatcher errors should be caught."""
        from core.pipeline import CommandPipeline

        pipeline = CommandPipeline()
        pipeline.intent_engine = AsyncMock()
        pipeline.dispatcher = AsyncMock()
        pipeline.context = MagicMock()
        pipeline.memory = AsyncMock()

        pipeline.context.build.return_value = {}
        pipeline.intent_engine.extract.return_value = {"intent": "chat"}
        pipeline.dispatcher.dispatch.side_effect = ConnectionError("MCP down")

        result = await pipeline.process("hello")

        assert result["status"] == "error"
        assert "MCP down" in result["error"]

    @pytest.mark.asyncio
    async def test_process_catches_memory_error(self):
        """Memory store errors should be caught."""
        from core.pipeline import CommandPipeline

        pipeline = CommandPipeline()
        pipeline.intent_engine = AsyncMock()
        pipeline.dispatcher = AsyncMock()
        pipeline.context = MagicMock()
        pipeline.memory = AsyncMock()

        pipeline.context.build.return_value = {}
        pipeline.intent_engine.extract.return_value = {"intent": "chat"}
        pipeline.dispatcher.dispatch.return_value = {"status": "success", "response": "ok"}
        pipeline.memory.add.side_effect = IOError("Disk full")

        result = await pipeline.process("hello")

        assert result["status"] == "error"
        assert "Disk full" in result["error"]
