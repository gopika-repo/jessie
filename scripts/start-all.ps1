# ============================================================
# NOVA — Start All Services (Windows PowerShell)
# ============================================================

Write-Host "🌌 Starting NOVA AI Desktop Assistant..." -ForegroundColor Cyan
Write-Host ""

# Start backend
Write-Host "▸ Starting FastAPI backend..." -ForegroundColor Yellow
$backend = Start-Process -NoNewWindow -PassThru -FilePath "..\.venv\Scripts\python.exe" -ArgumentList "-m", "uvicorn", "main:app", "--reload", "--host", "0.0.0.0", "--port", "8000" -WorkingDirectory ".\backend"

# Start frontend
Write-Host "▸ Starting React frontend..." -ForegroundColor Yellow
$frontend = Start-Process -NoNewWindow -PassThru -FilePath "npm.cmd" -ArgumentList "run", "dev" -WorkingDirectory ".\frontend"

Write-Host ""
Write-Host "✨ NOVA is running!" -ForegroundColor Green
Write-Host "   Frontend: http://localhost:5173" -ForegroundColor Gray
Write-Host "   Backend:  http://localhost:8000" -ForegroundColor Gray
Write-Host "   API Docs: http://localhost:8000/docs" -ForegroundColor Gray
Write-Host ""
Write-Host "Press Ctrl+C to stop all services." -ForegroundColor DarkGray

try {
    Wait-Process -Id $backend.Id, $frontend.Id
} finally {
    Stop-Process -Id $backend.Id -ErrorAction SilentlyContinue
    Stop-Process -Id $frontend.Id -ErrorAction SilentlyContinue
    Write-Host "🛑 NOVA stopped." -ForegroundColor Red
}
