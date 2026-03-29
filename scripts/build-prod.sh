#!/bin/bash
echo "📦 Building NOVA for Production Distribution..."

cd "$(dirname "$0")/.."

echo "1. Building React Frontend..."
cd frontend
npm install
npm run build
if [ $? -ne 0 ]; then
    echo "Frontend build failed. Aborting."
    exit 1
fi
echo "Frontend built successfully."

echo "2. Validating Python Environment..."
cd ../
# In production, we assume pyinstaller or just shipping the venv/poetry environment.
# Since we spawn via VENV path in backend-manager, we just ensure it exists.
if [ ! -d ".venv" ]; then
    echo "Creating virtual environment and installing python dependencies..."
    python -m venv .venv
    .venv/bin/pip install -r requirements.txt
    .venv/bin/playwright install chromium
fi
echo "Python environment structured."

echo "3. Packaging Electron App using electron-builder..."
cd electron
npm install
# Assumes electron-builder is configured in package.json to include backend directory
npx electron-builder --mac --win --linux

if [ $? -ne 0 ]; then
    echo "Electron packaging failed."
    exit 1
fi

echo "✅ Production Build Complete! Binaries generated in the 'dist' directory."
exit 0
