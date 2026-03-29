"""
NOVA MCP — File System Tools
OS file operations.
"""

import os
from pathlib import Path


async def read_file(path: str) -> dict:
    """Read a file's contents."""
    try:
        content = Path(path).read_text(encoding="utf-8")
        return {"action": "read_file", "path": path, "content": content}
    except Exception as e:
        return {"action": "read_file", "error": str(e)}


async def write_file(path: str, content: str) -> dict:
    """Write content to a file."""
    try:
        Path(path).write_text(content, encoding="utf-8")
        return {"action": "write_file", "path": path, "status": "written"}
    except Exception as e:
        return {"action": "write_file", "error": str(e)}


async def list_directory(path: str = ".") -> dict:
    """List files in a directory."""
    try:
        entries = os.listdir(path)
        return {"action": "list_dir", "path": path, "entries": entries}
    except Exception as e:
        return {"action": "list_dir", "error": str(e)}


import shutil


async def move_file(source: str, destination: str) -> dict:
    """Move or rename a file."""
    try:
        # Ensure destination directory exists
        os.makedirs(os.path.dirname(destination), exist_ok=True)
        shutil.move(source, destination)
        return {"action": "move_file", "source": source, "destination": destination, "status": "moved"}
    except Exception as e:
        return {"action": "move_file", "error": str(e)}


async def search_files(directory: str, pattern: str) -> dict:
    """Search for files matching a pattern."""
    results = list(Path(directory).rglob(pattern))
    top_results = results[:50]
    return {"action": "search_files", "pattern": pattern, "results": [str(p) for p in top_results]}


async def get_file_info(path: str) -> dict:
    """Get file metadata."""
    p = Path(path)
    if p.exists():
        stat = p.stat()
        return {"action": "file_info", "path": path, "size": stat.st_size, "exists": True}
    return {"action": "file_info", "path": path, "exists": False}
