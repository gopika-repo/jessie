import httpx
import logging
from typing import Dict, List, Any, Optional

logger = logging.getLogger("NOVA.ToolRegistry")

# Definitions of local MCP servers
MCP_SERVERS = {
    "browser": "http://localhost:8001",
    "whatsapp": "http://localhost:8002",
    "notes": "http://localhost:8003",
    "files": "http://localhost:8004",
    "system": "http://localhost:8005",
    "memory": "http://localhost:8006"
}

class ToolRegistry:
    def __init__(self):
        self.tools: List[Dict[str, Any]] = []
        self.tool_routes: Dict[str, str] = {} # maps tool_name -> server_url
        self.client_session: Optional[httpx.AsyncClient] = None

    async def _get_client(self) -> httpx.AsyncClient:
        if self.client_session is None or self.client_session.is_closed:
            self.client_session = httpx.AsyncClient(timeout=30.0)
        return self.client_session

    async def load_tools(self) -> List[Dict[str, Any]]:
        """Fetch /tools from all registered MCP servers to construct unified capabilities."""
        client = await self._get_client()
        loaded_tools = []
        
        for category, url in MCP_SERVERS.items():
            try:
                response = await client.get(f"{url}/tools")
                if response.status_code == 200:
                    data = response.json()
                    for t in data.get("tools", []):
                        # Ensure tool names are globally unique or mapped correctly
                        self.tool_routes[t["name"]] = url
                        loaded_tools.append(t)
                    logger.info(f"Loaded tools from {category} server.")
                else:
                    logger.warning(f"Failed to load tools from {category} server. Status: {response.status_code}")
            except httpx.RequestError as e:
                logger.error(f"Cannot connect to {category} server at {url}. Is it running?")
                
        self.tools = loaded_tools
        return loaded_tools

    def get_unified_schema(self) -> List[Dict[str, Any]]:
        """Return the unified list of tools to provide context to the LLM."""
        return self.tools
        
    async def execute_tool(self, tool_name: str, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """Route tool call execution to proper server endpoint."""
        if tool_name not in self.tool_routes:
            return {"status": "error", "error": f"Unknown tool: {tool_name}"}
            
        url = self.tool_routes[tool_name]
        logger.info(f"Routing tool call {tool_name} to {url}")
        
        client = await self._get_client()
        try:
            payload = {
                "tool_name": tool_name,
                "parameters": parameters
            }
            response = await client.post(f"{url}/execute", json=payload, timeout=60.0)
            
            if response.status_code != 200:
                error_body = response.text
                logger.error(f"Tool {tool_name} failed with status {response.status_code}: {error_body}")
                return {"status": "error", "error": error_body}
                
            return response.json()
        except httpx.RequestError as e:
            logger.error(f"Execution of {tool_name} failed due to connection err: {e}")
            return {"status": "error", "error": f"Connection error: {e}"}

    async def close(self):
        if self.client_session is not None and not self.client_session.is_closed:
            await self.client_session.aclose()
