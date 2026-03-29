# NOVA — Development Startup Script (Windows)

Write-Host "🚀 Starting NOVA AI Assistant..." -ForegroundColor Cyan

# 1. Check for Virtual Environment
if (!(Test-Path ".venv")) {
    Write-Host "❌ .venv not found. Please run 'python -m venv .venv' first." -ForegroundColor Red
    exit
}

# 2. Start Electron (which will trigger backend-manager.js)
Write-Host "📦 Launching Electron shell..." -ForegroundColor Green
npm run dev
