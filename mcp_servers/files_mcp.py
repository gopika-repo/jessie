import os
import shutil
import subprocess
import logging
import platform
from typing import Any, Dict, List
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("FilesMCP")

app = FastAPI(title="Files MCP Server", description="MCP server for local file management", version="1.0.0")

class ToolRequest(BaseModel):
    tool_name: str
    parameters: Dict[str, Any]

TOOLS = [
    {
        "name": "open_file",
        "description": "Open a file with the system's default application",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {"type": "string"}
            },
            "required": ["path"]
        }
    },
    {
        "name": "list_directory",
        "description": "List files and directories in a given path",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {"type": "string"}
            },
            "required": ["path"]
        }
    },
    {
        "name": "search_files",
        "description": "Search for files by filename and content in a given directory",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {"type": "string"},
                "directory": {"type": "string"}
            },
            "required": ["query", "directory"]
        }
    },
    {
        "name": "create_file",
        "description": "Create a new text file at the given path with content",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {"type": "string"},
                "content": {"type": "string"}
            },
            "required": ["path", "content"]
        }
    },
    {
        "name": "move_file",
        "description": "Move or rename a file from src to dest",
        "parameters": {
            "type": "object",
            "properties": {
                "src": {"type": "string"},
                "dest": {"type": "string"}
            },
            "required": ["src", "dest"]
        }
    },
    {
        "name": "delete_file",
        "description": "Delete a file or empty directory at the given path",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {"type": "string"}
            },
            "required": ["path"]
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
        if tool == "open_file":
            filepath = params.get("path")
            if not os.path.exists(filepath):
                raise HTTPException(status_code=404, detail="File not found")
            
            if platform.system() == "Windows":
                os.startfile(filepath)
            elif platform.system() == "Darwin":
                subprocess.call(["open", filepath])
            else:
                subprocess.call(["xdg-open", filepath])
                
            return {"status": "success", "message": f"Opened {filepath}"}

        elif tool == "list_directory":
            dir_path = params.get("path")
            if not os.path.exists(dir_path):
                raise HTTPException(status_code=404, detail="Directory not found")
            
            items = os.listdir(dir_path)
            result = []
            for item in items:
                full_path = os.path.join(dir_path, item)
                result.append({
                    "name": item,
                    "is_dir": os.path.isdir(full_path),
                    "size": os.path.getsize(full_path) if os.path.isfile(full_path) else 0
                })
            
            return {"status": "success", "path": dir_path, "contents": result}

        elif tool == "search_files":
            query = params.get("query").lower()
            directory = params.get("directory")
            
            if not os.path.exists(directory):
                raise HTTPException(status_code=404, detail="Directory not found")
                
            matched_files = []
            for root, dirs, files in os.walk(directory):
                for file in files:
                    full_path = os.path.join(root, file)
                    # filename match
                    if query in file.lower():
                        matched_files.append({"path": full_path, "match_type": "filename"})
                        continue
                        
                    # content match (try text read)
                    try:
                        with open(full_path, 'r', encoding='utf-8', errors='ignore') as f:
                            content = f.read().lower()
                            if query in content:
                                matched_files.append({"path": full_path, "match_type": "content"})
                    except Exception as e:
                        pass # Ignore binary files or read errors
            
            return {"status": "success", "results": matched_files}

        elif tool == "create_file":
            filepath = params.get("path")
            content = params.get("content")
            
            # Create dirs if needed
            os.makedirs(os.path.dirname(filepath), exist_ok=True)
            
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
                
            return {"status": "success", "path": filepath}

        elif tool == "move_file":
            src = params.get("src")
            dest = params.get("dest")
            if not os.path.exists(src):
                raise HTTPException(status_code=404, detail="Source not found")
                
            shutil.move(src, dest)
            return {"status": "success", "src": src, "dest": dest}

        elif tool == "delete_file":
            filepath = params.get("path")
            if not os.path.exists(filepath):
                raise HTTPException(status_code=404, detail="File not found")
                
            if os.path.isdir(filepath):
                os.rmdir(filepath)
            else:
                os.remove(filepath)
                
            return {"status": "success", "path": filepath}
            
        else:
            raise HTTPException(status_code=400, detail=f"Unknown tool: {tool}")
            
    except Exception as e:
        logger.error(f"Error executing {tool}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8004)
