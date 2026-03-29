import httpx
from typing import Optional, Dict, Any
from config import settings
from utils.logger import setup_logger

logger = setup_logger(__name__)


class ActionDispatcher:
    """Dispatches actions to MCP tool servers based on extracted intent."""

    def __init__(self):
        self.mcp_ports = {
            "browser": settings.MCP_BROWSER_PORT,
            "whatsapp": settings.MCP_WHATSAPP_PORT,
            "notes": settings.MCP_NOTES_PORT,
            "files": settings.MCP_FILES_PORT,
            "system": settings.MCP_SYSTEM_PORT,
            "memory": settings.MCP_MEMORY_PORT,
        }

    async def dispatch(self, intent: dict) -> dict:
        """
        Route an intent to the correct MCP server and execute the action.

        Args:
            intent: Structured intent from the IntentEngine.

        Returns:
            Execution result dict.
        """
        category = intent.get("intent", "chat")
        action = intent.get("action", "")
        params = intent.get("parameters", {})

        logger.info(f"Dispatching: {category}.{action} with params={params}")

        if category == "chat":
            return {
                "status": "success",
                "action": "chat",
                "response": intent.get("response", "I'm here to help!"),
            }

        port = self.mcp_ports.get(category)
        if not port:
            logger.warning(f"No MCP server registered for category: {category}")
            return {
                "status": "not_implemented",
                "action": f"{category}.{action}",
                "response": f"Action '{action}' in '{category}' is not yet supported.",
            }

        url = f"http://localhost:{port}/execute"
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    url,
                    json={
                        "tool_name": action,
                        "parameters": params
                    }
                )
                response.raise_for_status()
                result = response.json()
                
                # Format the response for the frontend
                return {
                    "status": "success",
                    "action": f"{category}.{action}",
                    "response": f"Executed {action} on {category} mcp successfully.",
                    "metadata": result
                }
        except Exception as e:
            logger.error(f"Failed to call MCP server {category} on port {port}: {e}")
            return {
                "status": "error",
                "action": f"{category}.{action}",
                "response": f"Failed to execute {action}: {str(e)}",
            }
