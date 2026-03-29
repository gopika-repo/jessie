"""
NOVA MCP — Notes Server
"""

import sys
sys.path.append("..")

from shared.base_server import BaseMCPServer
from tools import create_note, read_note, search_notes, list_notes, delete_note


class NotesServer(BaseMCPServer):
    async def setup(self):
        self.register_tool("create_note", create_note, "Create a note", {"title": {"type": "string"}, "content": {"type": "string"}})
        self.register_tool("read_note", read_note, "Read a note", {"note_id": {"type": "string"}})
        self.register_tool("search_notes", search_notes, "Search notes", {"query": {"type": "string"}})
        self.register_tool("list_notes", list_notes, "List notes", {"limit": {"type": "integer"}})
        self.register_tool("delete_note", delete_note, "Delete a note", {"note_id": {"type": "string"}})


if __name__ == "__main__":
    import asyncio
    server = NotesServer(name="notes", port=9003)
    asyncio.run(server.start())
