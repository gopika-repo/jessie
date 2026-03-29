import asyncio
import logging
import sqlite3
import os
import uuid
from typing import Any, Dict, List, Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import chromadb

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("NotesMCP")

app = FastAPI(title="Notes MCP Server", description="MCP server for note management and semantic search", version="1.0.0")

db_path = os.path.join(os.getcwd(), "notes.db")
chroma_path = os.path.join(os.getcwd(), "chroma_db")

# Global variables
sql_conn = None
chroma_client = None
chroma_collection = None

@app.on_event("startup")
async def startup_event():
    global sql_conn, chroma_client, chroma_collection
    try:
        # SQLite
        sql_conn = sqlite3.connect(db_path, check_same_thread=False)
        cursor = sql_conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS notes (
                id TEXT PRIMARY KEY,
                title TEXT,
                content TEXT,
                tags TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        sql_conn.commit()

        # ChromaDB
        chroma_client = chromadb.PersistentClient(path=chroma_path)
        chroma_collection = chroma_client.get_or_create_collection(name="notes")
        logger.info("Notes databases initialized.")
    except Exception as e:
        logger.error(f"Failed to initialize databases: {e}")

@app.on_event("shutdown")
async def shutdown_event():
    global sql_conn
    if sql_conn:
        sql_conn.close()
    logger.info("Notes server shutdown.")

class ToolRequest(BaseModel):
    tool_name: str
    parameters: Dict[str, Any]

TOOLS = [
    {
        "name": "create_note",
        "description": "Create a new note with title, content and tags",
        "parameters": {
            "type": "object",
            "properties": {
                "title": {"type": "string"},
                "content": {"type": "string"},
                "tags": {
                    "type": "array",
                    "items": {"type": "string"}
                }
            },
            "required": ["title", "content"]
        }
    },
    {
        "name": "search_notes",
        "description": "Semantically search for notes by query",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {"type": "string"},
                "limit": {"type": "integer", "default": 5}
            },
            "required": ["query"]
        }
    },
    {
        "name": "update_note",
        "description": "Update an existing note's content",
        "parameters": {
            "type": "object",
            "properties": {
                "note_id": {"type": "string"},
                "content": {"type": "string"}
            },
            "required": ["note_id", "content"]
        }
    },
    {
        "name": "list_notes",
        "description": "List all notes, optionally filtered by a tag",
        "parameters": {
            "type": "object",
            "properties": {
                "tag": {"type": "string"}
            }
        }
    },
    {
        "name": "delete_note",
        "description": "Delete a note by ID",
        "parameters": {
            "type": "object",
            "properties": {
                "note_id": {"type": "string"}
            },
            "required": ["note_id"]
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
        if tool == "create_note":
            title = params.get("title")
            content = params.get("content")
            tags = params.get("tags", [])
            note_id = str(uuid.uuid4())
            tags_str = ",".join(tags)

            cursor = sql_conn.cursor()
            cursor.execute("INSERT INTO notes (id, title, content, tags) VALUES (?, ?, ?, ?)",
                           (note_id, title, content, tags_str))
            sql_conn.commit()

            chroma_collection.add(
                documents=[content],
                metadatas=[{"title": title, "tags": tags_str}],
                ids=[note_id]
            )
            return {"status": "success", "note_id": note_id}

        elif tool == "search_notes":
            query = params.get("query")
            limit = params.get("limit", 5)

            results = chroma_collection.query(
                query_texts=[query],
                n_results=limit
            )
            
            notes = []
            if results["ids"] and len(results["ids"]) > 0:
                for i in range(len(results["ids"][0])):
                    notes.append({
                        "id": results["ids"][0][i],
                        "score": results["distances"][0][i] if "distances" in results else None,
                        "metadata": results["metadatas"][0][i],
                        "content": results["documents"][0][i]
                    })
            
            return {"status": "success", "results": notes}

        elif tool == "update_note":
            note_id = params.get("note_id")
            content = params.get("content")

            cursor = sql_conn.cursor()
            cursor.execute("UPDATE notes SET content = ? WHERE id = ?", (content, note_id))
            if cursor.rowcount == 0:
                raise HTTPException(status_code=404, detail="Note not found")
            sql_conn.commit()

            # Retrieve existing metadata
            existing = chroma_collection.get(ids=[note_id])
            metadata = existing["metadatas"][0] if existing["metadatas"] else {"title": "Updated"}

            chroma_collection.update(
                ids=[note_id],
                documents=[content],
                metadatas=[metadata]
            )
            return {"status": "success", "note_id": note_id}

        elif tool == "list_notes":
            tag = params.get("tag")
            cursor = sql_conn.cursor()
            if tag:
                # Basic string contains check; SQLite LIKE
                cursor.execute("SELECT id, title, content, tags FROM notes WHERE tags LIKE ?", (f"%{tag}%",))
            else:
                cursor.execute("SELECT id, title, content, tags FROM notes")
            
            rows = cursor.fetchall()
            notes = [{"id": r[0], "title": r[1], "content": r[2], "tags": r[3].split(",") if r[3] else []} for r in rows]
            return {"status": "success", "notes": notes}

        elif tool == "delete_note":
            note_id = params.get("note_id")
            
            cursor = sql_conn.cursor()
            cursor.execute("DELETE FROM notes WHERE id = ?", (note_id,))
            if cursor.rowcount == 0:
                raise HTTPException(status_code=404, detail="Note not found")
            sql_conn.commit()

            try:
                chroma_collection.delete(ids=[note_id])
            except Exception as e:
                logger.warning(f"Failed to delete note {note_id} from chroma: {e}")

            return {"status": "success", "deleted_id": note_id}
            
        else:
            raise HTTPException(status_code=400, detail=f"Unknown tool: {tool}")
            
    except Exception as e:
        logger.error(f"Error executing {tool}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8003)
