@echo off
title NOVA AI Launcher
echo.
echo  ============================================
echo   NOVA AI Assistant — Full Stack Launcher
echo  ============================================
echo.

echo  [1/3] Starting MCP Servers (ports 8001-8006)...
start "NOVA MCP Servers" cmd /k "cd /d %~dp0 && python start_servers.py"
timeout /t 5 /nobreak > nul

echo  [2/3] Starting Backend (port 8000)...
start "NOVA Backend" cmd /k "cd /d %~dp0\backend && uvicorn main:app --reload --host 0.0.0.0 --port 8000"
timeout /t 3 /nobreak > nul

echo  [3/3] Starting Frontend (port 5173)...
start "NOVA Frontend" cmd /k "cd /d %~dp0\frontend && npm run dev"
timeout /t 3 /nobreak > nul

echo.
echo  ============================================
echo   All services started!
echo.
echo   Frontend:    http://localhost:5173
echo   Backend:     http://localhost:8000
echo   MCP Servers: http://localhost:8001 - 8006
echo  ============================================
echo.
echo  Close this window or press any key to exit.
pause > nul
