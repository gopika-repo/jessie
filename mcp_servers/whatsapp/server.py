"""
NOVA MCP — WhatsApp Server
WhatsApp Web automation MCP server.
"""

import sys
sys.path.append("..")

from shared.base_server import BaseMCPServer
from tools import send_message, read_chat, get_unread_chats, send_media


class WhatsAppServer(BaseMCPServer):
    async def setup(self):
        self.register_tool("send_message", send_message, "Send a WhatsApp message", {"contact": {"type": "string"}, "message": {"type": "string"}})
        self.register_tool("read_chat", read_chat, "Read chat messages", {"contact": {"type": "string"}, "count": {"type": "integer"}})
        self.register_tool("get_unread_chats", get_unread_chats, "Get unread chats")
        self.register_tool("send_media", send_media, "Send media file", {"contact": {"type": "string"}, "file_path": {"type": "string"}})


if __name__ == "__main__":
    import asyncio
    server = WhatsAppServer(name="whatsapp", port=9002)
    asyncio.run(server.start())
