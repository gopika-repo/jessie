"""
NOVA — Ambient Intelligence Service
Proactive suggestions based on context, time, and user habits.
"""

from typing import List
from datetime import datetime
from utils.logger import setup_logger

logger = setup_logger(__name__)


class AmbientService:
    """Generates proactive suggestions based on user context and habits."""

    def __init__(self):
        self.suggestion_rules = []

    async def get_suggestions(self, context: dict = None) -> List[dict]:
        """
        Generate context-aware suggestions.

        Returns:
            List of suggestion dicts with icon, text, and action.
        """
        suggestions = []
        now = datetime.now()
        hour = now.hour

        # Time-based suggestions
        if 6 <= hour <= 9:
            suggestions.append({
                "icon": "☀️",
                "text": "Good morning! Want me to check your emails?",
                "action": {"intent": "browser", "action": "check_email"},
            })
        elif 12 <= hour <= 13:
            suggestions.append({
                "icon": "🍽️",
                "text": "Lunch time! Want to order food?",
                "action": {"intent": "browser", "action": "open_url"},
            })
        elif 17 <= hour <= 18:
            suggestions.append({
                "icon": "📋",
                "text": "End of day — summarize today's work?",
                "action": {"intent": "notes", "action": "create_summary"},
            })

        # TODO: Add habit-based suggestions from memory
        # TODO: Add calendar-based suggestions

        logger.debug(f"Generated {len(suggestions)} ambient suggestions")
        return suggestions
