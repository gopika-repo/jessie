#!/usr/bin/env bash
# ============================================================
# NOVA — First-Time Setup Script
# ============================================================
set -e

echo "🌌 NOVA — First-Time Setup"
echo "=========================="
echo ""

# 1. Node dependencies
echo "▸ Installing Node.js dependencies..."
npm install
cd frontend && npm install && cd ..

# 2. Python virtual environment
echo "▸ Creating Python virtual environment..."
python -m venv .venv
source .venv/bin/activate

# 3. Python dependencies
echo "▸ Installing Python dependencies..."
pip install -r requirements.txt

# 4. Playwright
echo "▸ Installing Playwright browsers..."
playwright install chromium

# 5. Create .env
if [ ! -f .env ]; then
    echo "▸ Creating .env from template..."
    cp .env.example .env
fi

# 6. Create data directories
echo "▸ Creating data directories..."
mkdir -p logs memory/chroma memory/sqlite models/piper models/porcupine models/whisper

echo ""
echo "✅ Setup complete!"
echo ""
echo "Next steps:"
echo "  1. Edit .env with your API keys"
echo "  2. Pull the LLM model: ollama pull llama3.2"
echo "  3. Start: npm run start"
