"""
NOVA — LLM Service
Integration with Ollama for local Llama 3.3 inference.
"""

import json
from typing import List, Optional
import httpx
from config import settings
from utils.logger import setup_logger

logger = setup_logger(__name__)


class LLMService:
    """Handles communication with the Ollama LLM server."""

    def __init__(self):
        self.base_url = settings.OLLAMA_HOST
        self.model = settings.OLLAMA_MODEL
        self.timeout = settings.OLLAMA_TIMEOUT

    async def chat(
        self,
        messages: List[dict],
        json_mode: bool = False,
        temperature: float = 0.7,
    ) -> dict:
        """
        Send a chat request to Ollama.

        Args:
            messages: List of message dicts (role + content).
            json_mode: If True, request JSON formatted response.
            temperature: LLM temperature parameter.

        Returns:
            Parsed response dict.
        """
        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": temperature,
            },
        }

        if json_mode:
            payload["format"] = "json"

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                f"{self.base_url}/api/chat",
                json=payload,
            )
            response.raise_for_status()
            data = response.json()

        content = data.get("message", {}).get("content", "")

        if json_mode:
            try:
                return json.loads(content)
            except json.JSONDecodeError:
                logger.warning(f"Failed to parse JSON response: {content[:100]}")
                return {"response": content}

        return {"response": content}

    async def generate(self, prompt: str, **kwargs) -> str:
        """Simple text generation (non-chat)."""
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            **kwargs,
        }

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            response = await client.post(
                f"{self.base_url}/api/generate",
                json=payload,
            )
            response.raise_for_status()

        return response.json().get("response", "")
