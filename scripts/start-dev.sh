#!/bin/bash
echo "🚀 Starting NOVA Development Environment..."

# Change to project root
cd "$(dirname "$0")/.."

# Check if deeply nested dependencies are installed
if [ ! -d "node_modules" ]; then
    echo "Installing root dependencies (Electron)..."
    npm install
fi

if [ ! -d "frontend/node_modules" ]; then
    echo "Installing frontend dependencies..."
    cd frontend && npm install && cd ..
fi

echo "Starting Vite Frontend Development Server..."
cd frontend
npm run dev &
FRONTEND_PID=$!

# Wait briefly for Vite to bind to port 5173
sleep 3

echo "Starting Electron Application (which spawns Python MCPs & Backend)..."
cd .. # Back to project root

# The root package.json actually holds our electron dependencies!
export NODE_ENV=development
npx electron electron/main.js &
ELECTRON_PID=$!

echo "NOVA is running. Press Ctrl+C to stop all services."

# Wait for electron process to die, then gently kill frontend
wait $ELECTRON_PID
echo "Shutting down..."
kill $FRONTEND_PID
exit 0
