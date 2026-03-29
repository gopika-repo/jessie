import os
import sys

# Ensure backend and mcp-servers are in path for shared/utils access
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(current_dir, "../../"))
if project_root not in sys.path:
    sys.path.append(project_root)
if os.path.join(project_root, "backend") not in sys.path:
    sys.path.append(os.path.join(project_root, "backend"))

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
import json
import asyncio
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

class BaseMCPServer(ABC):
    """Abstract base class for MCP tool servers using the official SDK."""

    def __init__(self, name: str, port: int):
        self.name = name
        self.port = port
        self.tools_metadata = {}
        self.mcp_server = Server(name)

    def register_tool(self, name: str, handler, description: str = "", parameters: dict = None):
        """Register a tool with the server."""
        self.tools_metadata[name] = {
            "handler": handler,
            "description": description,
            "parameters": parameters or {},
        }
        
        # Define the tool for the MCP SDK
        @self.mcp_server.list_tools()
        async def list_tools() -> List[Tool]:
            return [
                Tool(
                    name=n,
                    description=t["description"],
                    inputSchema=t["parameters"]
                ) for n, t in self.tools_metadata.items()
            ]

        @self.mcp_server.call_tool()
        async def call_tool(name: str, arguments: Optional[Dict[str, Any]]) -> List[TextContent]:
            if name not in self.tools_metadata:
                raise ValueError(f"Unknown tool: {name}")
            
            handler = self.tools_metadata[name]["handler"]
            result = await handler(**(arguments or {}))
            return [TextContent(type="text", text=json.dumps(result, indent=2))]

    @abstractmethod
    async def setup(self):
        """Register all tools for this server. Must be implemented by subclasses."""
        pass

    async def start(self):
        """Start the MCP server using stdio transport."""
        await self.setup()
        print(f"[{self.name}] MCP server starting on stdio...", file=sys.stderr)
        async with stdio_server() as (read_stream, write_stream):
            await self.mcp_server.run(
                read_stream,
                write_stream,
                self.mcp_server.create_initialization_options()
            )
