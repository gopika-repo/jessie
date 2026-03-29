"""
NOVA MCP — Browser Server
Playwright-based browser automation MCP server.
"""

import sys
sys.path.append("..")

from shared.base_server import BaseMCPServer
from tools import open_url, click_element, type_text, take_screenshot, get_page_content, navigate_back, search_google


class BrowserServer(BaseMCPServer):
    """MCP server for browser automation via Playwright."""

    async def setup(self):
        self.register_tool("open_url", open_url, "Open a URL in the browser", {"url": {"type": "string"}})
        self.register_tool("click_element", click_element, "Click an element", {"selector": {"type": "string"}})
        self.register_tool("type_text", type_text, "Type text into a field", {"selector": {"type": "string"}, "text": {"type": "string"}})
        self.register_tool("take_screenshot", take_screenshot, "Take a screenshot", {"path": {"type": "string"}})
        self.register_tool("get_page_content", get_page_content, "Get page text content")
        self.register_tool("navigate_back", navigate_back, "Navigate back")
        self.register_tool("search_google", search_google, "Search Google", {"query": {"type": "string"}})


if __name__ == "__main__":
    import asyncio
    server = BrowserServer(name="browser", port=9001)
    asyncio.run(server.start())
