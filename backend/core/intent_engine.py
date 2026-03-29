"""
NOVA — Intent Engine
Uses the local LLM to extract intents and parameters from natural language commands.
"""

from typing import Optional
from services.llm_service import LLMService
from utils.logger import setup_logger

logger = setup_logger(__name__)


SYSTEM_PROMPT = """You are NOVA, an AI desktop assistant's intent extraction engine.
Given a user command, extract:
1. intent: The action category (browser, whatsapp, notes, files, system, memory, chat)
2. action: The specific action to take
3. parameters: Key-value pairs of action parameters

Respond in JSON format:
{"intent": "...", "action": "...", "parameters": {...}, "response": "..."}
"""


class IntentEngine:
    """Extracts structured intents from natural language using the LLM."""

    def __init__(self):
        self.llm = LLMService()

    async def extract(self, text: str, context: Optional[dict] = None) -> dict:
        """
        Parse a natural language command into a structured intent.

        Args:
            text: The user's command text.
            context: Optional conversation context.

        Returns:
            Dict with intent, action, parameters, and response text.
        """
        logger.info(f"Extracting intent from: {text}")

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
        ]

        if context:
            messages.append({"role": "user", "content": f"Context: {context}"})

        messages.append({"role": "user", "content": text})

        result = await self.llm.chat(messages, json_mode=True)
        logger.info(f"Extracted intent: {result.get('intent')} → {result.get('action')}")
        return result
