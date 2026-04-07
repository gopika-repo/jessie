import logging
import re
from typing import Optional, Any

logger = logging.getLogger("NOVA.IntentParser")

# Simple rule-based definitions for fast intent capture
INTENT_KEYWORDS = {
    "browser_action": [r"\bsearch\b", r"\bbrowser\b", r"\bnavigate\b", r"\bgoogle\b", r"\bclick\b", r"\btype\b", r"\bscroll\b"],
    "communication": [r"\bmessage\b", r"\bwhatsapp\b", r"\btext\b", r"\bsend to\b", r"\bcontact\b"],
    "notes": [r"\bnote\b", r"\bremind me to\b", r"\bwrite down\b", r"\btodo\b", r"\bto-do\b"],
    "files": [r"\bfile\b", r"\bfolder\b", r"\bdirectory\b", r"\bmove\b", r"\bcopy\b", r"\bdelete\b"],
    "system": [r"\bopen app\b", r"\bstart\b", r"\blaunch\b", r"\bvolume\b", r"\bmem usage\b", r"\bscreenshot\b", r"\bclipboard\b", r"\bfocus\b"],
    "memory": [r"\bremember\b", r"\brecall\b", r"\bwho is\b", r"\bmy preference\b", r"\bmy habit\b"],
    "chitchat": [r"\bhello\b", r"\bhi\b", r"\bhow are you\b", r"\bjoke\b", r"\bthanks\b", r"\bthank you\b"]
}

class IntentParser:
    def __init__(self, use_llm_fallback: bool = True):
        self.use_llm_fallback = use_llm_fallback

    async def parse_intent(self, user_input: str, fast_llm_client: Optional[Any] = None) -> str:
        """
        Quickly classify intent. First attempts a high-speed RegEx/keyword match.
        Falls back to a fast LLM categorization if no confident match is found.
        """
        text = user_input.lower().strip()
        
        # 1. Rule-based Fast Path
        matches = {}
        for intent, patterns in INTENT_KEYWORDS.items():
            score = 0
            for pattern in patterns:
                if re.search(pattern, text):
                    score += 1
            if score > 0:
                matches[intent] = score
                
        if matches:
            # Sort by highest score
            best_intent = max(matches, key=matches.get)
            logger.info(f"Intent matched '{best_intent}' via rule-based path.")
            return best_intent

        # 2. Fast LLM Fallback (latency-sensitive path for ambiguity)
        if self.use_llm_fallback and fast_llm_client:
            prompt = (
                "Categorize the following user request into EXACTLY one of these categories: "
                "browser_action, communication, notes, files, system, memory, chitchat. \n"
                f"User: '{user_input}'\n"
                "Output ONLY the category name. Example: system"
            )
            
            try:
                llm_intent = await fast_llm_client.generate_fast(prompt)
                parsed = llm_intent.strip().lower()
                
                # Check if it responded with one of our exact categories
                if parsed in INTENT_KEYWORDS:
                    logger.info(f"Intent matched '{parsed}' via fast LLM path.")
                    return parsed
            except Exception as e:
                logger.warning(f"Fast LLM fallback failed: {e}")
                
        # Default fallback
        logger.info("No intent confidently matched. Defaulting to chitchat.")
        return "chitchat"
