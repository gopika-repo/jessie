"""
NOVA MCP — Calendar Server
"""

import sys
sys.path.append("..")

from shared.base_server import BaseMCPServer
from tools import create_event, list_events, delete_event, get_upcoming_events, set_reminder


class CalendarServer(BaseMCPServer):
    async def setup(self):
        self.register_tool("create_event", create_event, "Create event", {"title": {"type": "string"}, "date": {"type": "string"}})
        self.register_tool("list_events", list_events, "List events for date", {"date": {"type": "string"}})
        self.register_tool("delete_event", delete_event, "Delete event", {"event_id": {"type": "string"}})
        self.register_tool("get_upcoming_events", get_upcoming_events, "Get upcoming events", {"count": {"type": "integer"}})
        self.register_tool("set_reminder", set_reminder, "Set a reminder", {"title": {"type": "string"}, "datetime_str": {"type": "string"}})


if __name__ == "__main__":
    import asyncio
    server = CalendarServer(name="calendar", port=9006)
    asyncio.run(server.start())
