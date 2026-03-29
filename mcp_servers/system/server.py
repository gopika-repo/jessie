"""
NOVA MCP — System Server
OS automation MCP server using PyAutoGUI.
"""

import sys
sys.path.append("..")

from shared.base_server import BaseMCPServer
from tools import open_application, take_system_screenshot, press_hotkey, type_keyboard, click_screen, get_system_info, lock_screen, set_volume


class SystemServer(BaseMCPServer):
    async def setup(self):
        self.register_tool("open_application", open_application, "Open an app", {"app_name": {"type": "string"}})
        self.register_tool("take_screenshot", take_system_screenshot, "Screenshot", {"path": {"type": "string"}})
        self.register_tool("press_hotkey", press_hotkey, "Press hotkey", {"keys": {"type": "array"}})
        self.register_tool("type_keyboard", type_keyboard, "Type text", {"text": {"type": "string"}})
        self.register_tool("click_screen", click_screen, "Click at coordinates", {"x": {"type": "integer"}, "y": {"type": "integer"}})
        self.register_tool("get_system_info", get_system_info, "Get system info")
        self.register_tool("lock_screen", lock_screen, "Lock screen")
        self.register_tool("set_volume", set_volume, "Set volume", {"level": {"type": "integer"}})


if __name__ == "__main__":
    import asyncio
    server = SystemServer(name="system", port=9005)
    asyncio.run(server.start())
