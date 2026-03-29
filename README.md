<div align="center">

# 🌌 NOVA — AI Desktop Assistant

**A fully autonomous, Jarvis-like voice-controlled AI agent that executes real actions natively on your Operating System, browsers, and applications.**

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Platform](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-lightgrey.svg)
![LLM](https://img.shields.io/badge/LLM-Llama%203.3%20(Local)-green.svg)

</div>

---

## ✨ Features

- **Holographic Floating UI:** A sleek, frameless React window with blur/vibrancy effects.
- **Microservice Orchestrator Loop:** Powered by our `backend-manager.js` executing native Python FastAPI servers safely via IPC.
- 🎙️ **Voice Mechanics:** Sub-second continuous listening STT with Faster-Whisper and real-time offline TTS with Piper.
- 🧠 **Local LLM:** Powered entirely locally by Llama 3.3 via Ollama (no data leaves your machine).
- 🌐 **6 Specialized MCP Servers:**
  1. **Browser** (Port 8001): Playwright-based navigation.
  2. **WhatsApp** (Port 8002): Session-persistent chat operations.
  3. **Notes** (Port 8003): SQLite + ChromaDB note creation and semantic fetching.
  4. **Files** (Port 8004): Read, move, execute, and crawl local directories.
  5. **System** (Port 8005): PyAutoGUI OS-level controls (Volume, App Focus, Clipboard, Stats).
  6. **Memory** (Port 8006): ChromaDB integrated Long-Term persistent memory graphs.

---

## 🏗️ Architecture

```text
┌────────────────────────────────────────────────────────────┐
│                      Electron Shell                        │
│ ┌────────────────────────────────────────────────────────┐ │
│ │                  React UI (Vite)                       │ │
│ │ NovaOrb │ ChatTranscript │ TaskFeedPanel │ MemoryPanel │ │
│ └─────────────────────────┬──────────────────────────────┘ │
│                           │ WebSocket (ws://127.0.0.1)     │
└───────────────────────────┼────────────────────────────────┘
                            │
┌───────────────────────────▼────────────────────────────────┐
│                   Python FastAPI Backend                   │
│ ┌────────────────────────────────────────────────────────┐ │
│ │ Agent Orchestrator: (ReAct pattern loop)               │ │
│ │ LLMClient ↔ IntentParser ↔ ToolRegistry ↔ MCP Routing  │ │
│ └────────────────────────────────────────────────────────┘ │
└────────────┬───────────┬────────────┬───────────┬──────────┘
             │           │            │           │     
        [port8001]  [port8002]   [port8003]  [...and so on]
      Browser MCP  WhatsApp MCP   Notes MCP   System MCPs
```

## 🚀 Full Setup Guide

### 1. Prerequisites
- **Node.js** v18+ 
- **Python** v3.10+
- **Ollama** installed running `llama3.3` (`ollama pull llama3.3`)

### 2. Environment Preparation

Clone the repository and jump in:
```bash
git clone https://github.com/your-username/nova-ai-assistant.git
cd nova-ai-assistant
```

Create your configuration:
```bash
cp .env.example .env
```
*(Customize your `.env` for hardware optimization like STT_DEVICE="cuda")*

### 3. Install Python Core Ecosystem

It is required to use a `.venv` internally due to Electron's automated subprocess spawning bindings looking exactly for `.venv`.

```bash
# Generate the Virtual Environment
python -m venv .venv

# Activate it
source .venv/bin/activate      # On macOS/Linux
.venv\Scripts\activate         # On Windows PowerShell

# Install Packages
pip install -r requirements.txt
pip install fastapi uvicorn pydantic playwright chromadb pyautogui psutil pygetwindow pyperclip
playwright install chromium
```

### 4. Install JavaScript Tiers

Install both electron wrapper dependencies and frontend React dependencies.

```bash
# 1. Install Electron Core
cd electron
npm install

# 2. Install React Frontend
cd ../frontend
npm install
cd ..
```

---

## 🏃 Running NOVA

Start the entire software stack smoothly using the built-in development bash script. 

```powershell
# Windows (PowerShell):
./scripts/start-dev.ps1

# macOS/Linux (Bash):
./scripts/start-dev.sh
```

**Using the Desktop Application**:
1. Global Shortcut to Show/Hide NOVA at any time: `Ctrl + Space` (Or `Cmd + Space` on Mac).
2. Look at the bottom right task bar (System Tray) to see NOVA's pulse status.
3. Once open, hit the **Mic** button or type naturally in the transparent frame.

---

## 📦 Building For Production

Once ready to compile into a `.exe` or an `.app` file bundle, run:

```bash
# Make sure frontend is built, then packages via electron-builder
./scripts/build-prod.sh
```

## 📄 License
MIT © Gomathi D
