# ============================================================
# NOVA — First-Time Setup Script (Windows PowerShell)
# ============================================================

Write-Host "🌌 NOVA — First-Time Setup" -ForegroundColor Cyan
Write-Host "==========================" -ForegroundColor Cyan
Write-Host ""

# 1. Node dependencies
Write-Host "▸ Installing Node.js dependencies..." -ForegroundColor Yellow
npm install
Push-Location frontend; npm install; Pop-Location

# 2. Python virtual environment
Write-Host "▸ Creating Python virtual environment..." -ForegroundColor Yellow
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 3. Python dependencies
Write-Host "▸ Installing Python dependencies..." -ForegroundColor Yellow
pip install -r requirements.txt

# 4. Playwright
Write-Host "▸ Installing Playwright browsers..." -ForegroundColor Yellow
playwright install chromium

# 5. Create .env
if (-not (Test-Path .env)) {
    Write-Host "▸ Creating .env from template..." -ForegroundColor Yellow
    Copy-Item .env.example .env
}

# 6. Create data directories
Write-Host "▸ Creating data directories..." -ForegroundColor Yellow
$dirs = @("logs", "memory\chroma", "memory\sqlite", "models\piper", "models\porcupine", "models\whisper")
foreach ($dir in $dirs) {
    New-Item -ItemType Directory -Force -Path $dir | Out-Null
}

Write-Host ""
Write-Host "✅ Setup complete!" -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:" -ForegroundColor White
Write-Host "  1. Edit .env with your API keys" -ForegroundColor Gray
Write-Host "  2. Pull the LLM model: ollama pull llama3.2" -ForegroundColor Gray
Write-Host "  3. Start: npm run start" -ForegroundColor Gray
