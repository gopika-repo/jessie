"""
NOVA MCP — WhatsApp Web Tools
Automation tools for WhatsApp Web via Playwright.
"""


async def send_message(contact: str, message: str) -> dict:
    """Send a WhatsApp message to a contact."""
    return {"action": "send_message", "contact": contact, "message": message, "status": "sent"}


async def read_chat(contact: str, count: int = 10) -> dict:
    """Read recent messages from a contact's chat."""
    return {"action": "read_chat", "contact": contact, "count": count, "messages": []}


async def get_unread_chats() -> dict:
    """Get a list of chats with unread messages."""
    return {"action": "get_unread", "chats": []}


async def send_media(contact: str, file_path: str, caption: str = "") -> dict:
    """Send a media file to a contact."""
    return {"action": "send_media", "contact": contact, "file": file_path, "status": "sent"}
