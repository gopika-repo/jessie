"""
NOVA MCP — Shared Protocol Helpers
Common utilities for MCP message formatting and parsing.
"""

import json
from typing import Any, Optional
from datetime import datetime


def create_tool_response(success: bool, result: Any = None, error: Optional[str] = None) -> dict:
    """Create a standard MCP tool response."""
    return {
        "success": success,
        "result": result,
        "error": error,
        "timestamp": datetime.utcnow().isoformat(),
    }


def create_tool_definition(name: str, description: str, parameters: dict) -> dict:
    """Create a standard MCP tool definition."""
    return {
        "name": name,
        "description": description,
        "inputSchema": {
            "type": "object",
            "properties": parameters,
        },
    }


def parse_mcp_message(raw: str) -> dict:
    """Parse an incoming MCP protocol message."""
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {"error": "Invalid JSON", "raw": raw}
