@echo off
setlocal

:: start-dev.bat
:: Starts all developer environments for NOVA

echo Starting Ollama...
start "Ollama Serve" cmd /k "ollama serve"

echo Starting FastAPI Backend...
start "NOVA Backend" cmd /k "cd backend && venv\Scripts\activate && uvicorn main:app --reload --host 0.0.0.0 --port 8000"

echo Starting MCP Servers (Simulated in 1 terminal via Python script or individual)...
start "NOVA MCP Servers" cmd /k "cd backend && venv\Scripts\activate && echo Starting MCPs... && start python -m mcp_servers.system.server && start python -m mcp_servers.files.server && start python -m mcp_servers.notes.server && start python -m mcp_servers.whatsapp.server && start python -m mcp_servers.browser.server && start python -m mcp_servers.calendar.server"

echo Starting Frontend and Electron Dev...
start "NOVA Electron" cmd /k "npm run start"

echo All services launched!
