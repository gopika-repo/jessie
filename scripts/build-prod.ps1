# NOVA Assistant — Production Build Script (Windows)

Write-Host "🏗️ Preparing production build for NOVA..." -ForegroundColor Cyan

# 1. Build Frontend
Write-Host "🎨 Building React frontend..." -ForegroundColor Green
cd frontend
npm run build
cd ..

# 2. Package Electron App
Write-Host "📦 Packaging with Electron Builder..." -ForegroundColor Green
npm run build

Write-Host "✅ Build complete! Check the 'dist' folder." -ForegroundColor Cyan
