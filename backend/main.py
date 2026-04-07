from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import psutil, time, json, httpx
from datetime import datetime
from agent.orchestrator import process_message

START_TIME = time.time()

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("NOVA Backend starting...")
    yield
    print("NOVA Backend shutting down...")

app = FastAPI(lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.get("/api/status")
async def get_status():
    uptime = int(time.time() - START_TIME)
    ollama_status = await check_ollama()
    return {
        "status": "online",
        "uptime": uptime,
        "timestamp": datetime.now().isoformat(),
        "services": {
            "backend": "online",
            "ollama": ollama_status,
        },
        "system": {
            "cpu": psutil.cpu_percent(),
            "ram": psutil.virtual_memory().percent,
        }
    }

async def check_ollama():
    try:
        async with httpx.AsyncClient(timeout=2) as client:
            r = await client.get("http://localhost:11434")
            return "online" if r.status_code == 200 else "offline"
    except:
        return "offline"

connected_clients = []

@app.websocket("/ws/nova")
async def websocket_nova(websocket: WebSocket):
    await websocket.accept()
    connected_clients.append(websocket)
    try:
        await websocket.send_json({"type": "idle"})
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            await handle_message(websocket, message)
    except WebSocketDisconnect:
        if websocket in connected_clients:
            connected_clients.remove(websocket)
    except Exception as e:
        if websocket in connected_clients:
            connected_clients.remove(websocket)

async def handle_message(websocket: WebSocket, message: dict):
    msg_type = message.get("type")
    
    if msg_type == "user_message":
        text = message.get("text", "").strip()
        if not text:
            return
        
        await websocket.send_json({
            "type": "thinking",
            "thought": f"Processing: {text}"
        })
        
        response = await process_message(text, websocket)
        
        await websocket.send_json({
            "type": "response",
            "text": response
        })
        await websocket.send_json({"type": "idle"})
    
    elif msg_type == "toggle_mic":
        await websocket.send_json({"type": "recording_start"})
