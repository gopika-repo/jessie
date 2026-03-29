"""
NOVA MCP — Files Server
"""

import sys
sys.path.append("..")

from shared.base_server import BaseMCPServer
from tools import read_file, write_file, list_directory, move_file, search_files, get_file_info


class FilesServer(BaseMCPServer):
    async def setup(self):
        self.register_tool("read_file", read_file, "Read a file", {"path": {"type": "string"}})
        self.register_tool("write_file", write_file, "Write to a file", {"path": {"type": "string"}, "content": {"type": "string"}})
        self.register_tool("list_directory", list_directory, "List directory contents", {"path": {"type": "string"}})
        self.register_tool("move_file", move_file, "Move/rename a file", {"source": {"type": "string"}, "destination": {"type": "string"}})
        self.register_tool("search_files", search_files, "Search files by pattern", {"directory": {"type": "string"}, "pattern": {"type": "string"}})
        self.register_tool("get_file_info", get_file_info, "Get file info", {"path": {"type": "string"}})


if __name__ == "__main__":
    import asyncio
    server = FilesServer(name="files", port=9004)
    asyncio.run(server.start())
