@echo off
setlocal

start "Browser MCP" cmd /k "cd backend && python -m uvicorn mcp_servers.browser_mcp:app --port 8001"
start "WhatsApp MCP" cmd /k "cd backend && python -m uvicorn mcp_servers.whatsapp_mcp:app --port 8002"
start "Notes MCP" cmd /k "cd backend && python -m uvicorn mcp_servers.notes_mcp:app --port 8003"
start "Files MCP" cmd /k "cd backend && python -m uvicorn mcp_servers.files_mcp:app --port 8004"
start "System MCP" cmd /k "cd backend && python -m uvicorn mcp_servers.system_mcp:app --port 8005"
start "Memory MCP" cmd /k "cd backend && python -m uvicorn mcp_servers.memory_mcp:app --port 8006"
