"""
NOVA — Command Pipeline
Voice → Intent → Action → Response pipeline.
"""

from typing import Optional
from core.intent_engine import IntentEngine
from core.action_dispatcher import ActionDispatcher
from core.context_manager import ContextManager
from memory.memory_manager import MemoryManager
from utils.logger import setup_logger

logger = setup_logger(__name__)


class CommandPipeline:
    """
    Orchestrates the full command processing pipeline:
    1. Receive text (from voice STT or direct text input)
    2. Extract intent via LLM
    3. Dispatch action to MCP server
    4. Store interaction in memory
    5. Return response
    """

    def __init__(self):
        self.intent_engine = IntentEngine()
        self.dispatcher = ActionDispatcher()
        self.context = ContextManager()
        self.memory = MemoryManager()

    async def process(self, text: str, context: Optional[dict] = None) -> dict:
        """Process a command through the full pipeline."""
        logger.info(f"Pipeline processing: {text}")

        try:
            # 1. Build context
            full_context = self.context.build(text, context)

            # 2. Extract intent
            intent = await self.intent_engine.extract(text, full_context)

            # 3. Dispatch action
            result = await self.dispatcher.dispatch(intent)

            # 4. Store in memory
            await self.memory.add(
                content=f"User: {text}\nNOVA: {result.get('response', '')}",
                category="interaction",
                metadata={"intent": intent.get("intent"), "action": intent.get("action")},
            )

            # 5. Update context
            self.context.update(text, result)

            return result

        except Exception as e:
            logger.error(f"Pipeline error: {e}")
            return {
                "status": "error",
                "response": f"Something went wrong: {str(e)}",
                "error": str(e),
            }
