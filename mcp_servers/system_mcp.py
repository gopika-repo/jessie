import os
import psutil
import pygetwindow as gw
import pyautogui
import pyperclip
import subprocess
import platform
import base64
import io
import logging
import time
from typing import Any, Dict, List
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from PIL import Image

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("SystemMCP")

app = FastAPI(title="System MCP Server", description="MCP server for system operations", version="1.0.0")

class ToolRequest(BaseModel):
    tool_name: str
    parameters: Dict[str, Any]

TOOLS = [
    {
        "name": "open_application",
        "description": "Launch an installed application by name or path",
        "parameters": {
            "type": "object",
            "properties": {
                "app_name": {"type": "string"}
            },
            "required": ["app_name"]
        }
    },
    {
        "name": "get_system_stats",
        "description": "Return CPU, RAM, disk, and battery statistics",
        "parameters": {
            "type": "object",
            "properties": {}
        }
    },
    {
        "name": "set_volume",
        "description": "Set system volume level (0-100)",
        "parameters": {
            "type": "object",
            "properties": {
                "level": {"type": "integer"}
            },
            "required": ["level"]
        }
    },
    {
        "name": "take_screenshot",
        "description": "Take a screenshot of the whole screen",
        "parameters": {
            "type": "object",
            "properties": {}
        }
    },
    {
        "name": "get_clipboard",
        "description": "Get current text from clipboard",
        "parameters": {
            "type": "object",
            "properties": {}
        }
    },
    {
        "name": "set_clipboard",
        "description": "Set text to clipboard",
        "parameters": {
            "type": "object",
            "properties": {
                "text": {"type": "string"}
            },
            "required": ["text"]
        }
    },
    {
        "name": "list_running_apps",
        "description": "List all visible running application windows",
        "parameters": {
            "type": "object",
            "properties": {}
        }
    },
    {
        "name": "focus_window",
        "description": "Bring an application window to the foreground by name",
        "parameters": {
            "type": "object",
            "properties": {
                "app_name": {"type": "string"}
            },
            "required": ["app_name"]
        }
    }
]

@app.get("/tools")
async def get_tools():
    return {"tools": TOOLS}

@app.post("/execute")
async def execute_tool(req: ToolRequest):
    tool = req.tool_name
    params = req.parameters
    logger.info(f"Executing tool {tool} with params {params}")
    
    try:
        if tool == "open_application":
            app_name = params.get("app_name")
            if not app_name:
                raise HTTPException(status_code=400, detail="app_name is required")
            
            if platform.system() == "Windows":
                # Fallback to start
                try:
                    os.startfile(app_name)
                except Exception:
                    # try launching via cmd
                    subprocess.Popen(app_name, shell=True)
            elif platform.system() == "Darwin":
                subprocess.Popen(["open", "-a", app_name])
            else:
                subprocess.Popen([app_name])
            return {"status": "success", "app_launched": app_name}

        elif tool == "get_system_stats":
            cpu = psutil.cpu_percent(interval=0.1)
            mem = psutil.virtual_memory()
            disk = psutil.disk_usage('/')
            battery = psutil.sensors_battery()
            
            stats = {
                "cpu_percent": cpu,
                "ram_percent": mem.percent,
                "ram_total_gb": round(mem.total / (1024**3), 2),
                "disk_percent": disk.percent,
                "disk_free_gb": round(disk.free / (1024**3), 2),
                "battery_percent": battery.percent if battery else "N/A",
                "power_plugged": battery.power_plugged if battery else "N/A"
            }
            return {"status": "success", "stats": stats}

        elif tool == "set_volume":
            level_raw = params.get("level")
            if level_raw is None:
                raise HTTPException(status_code=400, detail="level is required")
            level = int(level_raw)
            level = max(0, min(100, level))
            if platform.system() == "Windows":
                # Hacky but standard without external non-standard libs
                # Send volume down 50 times, then volume up specific times
                import time
                pyautogui.press('volumemute')
                pyautogui.press('volumemute') # To ensure unmuted
                for _ in range(50):
                    pyautogui.press('volumedown')
                for _ in range(int(level) // 2):
                    pyautogui.press('volumeup')
            elif platform.system() == "Darwin":
                subprocess.call(['osascript', '-e', f'set volume output volume {level}'])
            else:
                subprocess.call(['amixer', '-D', 'pulse', 'sset', 'Master', f'{level}%'])
                
            return {"status": "success", "volume_set": level}

        elif tool == "take_screenshot":
            screenshot = pyautogui.screenshot()
            img_byte_arr = io.BytesIO()
            screenshot.save(img_byte_arr, format='PNG')
            base64_img = base64.b64encode(img_byte_arr.getvalue()).decode('utf-8')
            return {"status": "success", "screenshot_base64": base64_img}

        elif tool == "get_clipboard":
            text = pyperclip.paste()
            return {"status": "success", "clipboard": text}

        elif tool == "set_clipboard":
            text = params.get("text")
            pyperclip.copy(text)
            return {"status": "success", "clipboard_set": text}

        elif tool == "list_running_apps":
            if platform.system() == "Windows" or platform.system() == "Darwin":
                windows = gw.getAllTitles()
                # filter empty titles
                running = [w for w in windows if w.strip()]
                return {"status": "success", "running_apps": running}
            else:
                return {"status": "error", "message": "Window listing not fully supported on this OS"}

        elif tool == "focus_window":
            app_name = params.get("app_name")
            try:
                win = gw.getWindowsWithTitle(app_name)[0]
                win.activate()
                return {"status": "success", "focused": win.title}
            except IndexError:
                raise HTTPException(status_code=404, detail="Window not found")
            except gw.PyGetWindowException:
                # Windows might not allow focusing if background
                win.minimize()
                win.restore()
                return {"status": "success", "focused": win.title, "note": "used workaround"}

        else:
            raise HTTPException(status_code=400, detail=f"Unknown tool: {tool}")
            
    except Exception as e:
        logger.error(f"Error executing {tool}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8005)
