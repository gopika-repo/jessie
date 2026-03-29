"""
NOVA — Context Manager
Manages conversation context and session state.
"""

from typing import Optional, List
from collections import deque
from utils.logger import setup_logger

logger = setup_logger(__name__)


class ContextManager:
    """Tracks conversation history and builds context for the LLM."""

    def __init__(self, max_history: int = 20):
        self.history: deque = deque(maxlen=max_history)
        self.session_data: dict = {}

    def build(self, text: str, extra_context: Optional[dict] = None) -> dict:
        """Build context for intent extraction."""
        context = {
            "history": list(self.history),
            "session": self.session_data,
        }
        if extra_context:
            context.update(extra_context)
        return context

    def update(self, user_input: str, result: dict):
        """Update context after a command is processed."""
        self.history.append({
            "user": user_input,
            "response": result.get("response", ""),
            "action": result.get("action", ""),
        })

    def set_session_data(self, key: str, value):
        """Store session-specific data."""
        self.session_data[key] = value

    def clear(self):
        """Reset context."""
        self.history.clear()
        self.session_data.clear()
