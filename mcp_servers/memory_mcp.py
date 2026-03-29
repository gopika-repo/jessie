import os
import sqlite3
import json
import uuid
import logging
import chromadb
from typing import Any, Dict, List, Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("MemoryMCP")

app = FastAPI(title="Memory MCP Server", description="MCP server for agent long-term memory", version="1.0.0")

db_path = os.path.join(os.getcwd(), "memory.db")
chroma_path = os.path.join(os.getcwd(), "memory_chroma")

sql_conn = None
chroma_client = None
mem_collection = None

@app.on_event("startup")
async def startup_event():
    global sql_conn, chroma_client, mem_collection
    try:
        sql_conn = sqlite3.connect(db_path, check_same_thread=False)
        cursor = sql_conn.cursor()
        
        # Table for structured facts and settings
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS facts (
                id TEXT PRIMARY KEY,
                category TEXT,
                key TEXT,
                value TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Table for contacts
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS contacts (
                id TEXT PRIMARY KEY,
                name TEXT,
                info TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Table for action logs
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS action_log (
                id TEXT PRIMARY KEY,
                action TEXT,
                result TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        sql_conn.commit()

        # ChromaDB for semantic recall
        chroma_client = chromadb.PersistentClient(path=chroma_path)
        mem_collection = chroma_client.get_or_create_collection(name="memories")
        logger.info("Memory databases initialized.")
    except Exception as e:
        logger.error(f"Failed to init memory databases: {e}")

@app.on_event("shutdown")
async def shutdown_event():
    global sql_conn
    if sql_conn:
        sql_conn.close()

class ToolRequest(BaseModel):
    tool_name: str
    parameters: Dict[str, Any]

TOOLS = [
    {
        "name": "remember",
        "description": "Store a fact or memory in long-term storage",
        "parameters": {
            "type": "object",
            "properties": {
                "key": {"type": "string"},
                "value": {"type": "string"},
                "category": {"type": "string", "description": "e.g., 'fact', 'preference', 'habit'"}
            },
            "required": ["key", "value", "category"]
        }
    },
    {
        "name": "recall",
        "description": "Semantic search across all stored memories",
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
        "name": "get_contacts",
        "description": "Retrieve all known contacts and their info",
        "parameters": {
            "type": "object",
            "properties": {}
        }
    },
    {
        "name": "add_contact",
        "description": "Add or update a person in the contacts list",
        "parameters": {
            "type": "object",
            "properties": {
                "name": {"type": "string"},
                "info": {
                    "type": "object", 
                    "description": "Dictionary of contact info like phone, email, notes"
                }
            },
            "required": ["name", "info"]
        }
    },
    {
        "name": "get_preferences",
        "description": "Retrieve user habits and preferences",
        "parameters": {
            "type": "object",
            "properties": {}
        }
    },
    {
        "name": "log_action",
        "description": "Log an action taken by the AI for future context",
        "parameters": {
            "type": "object",
            "properties": {
                "action": {"type": "string"},
                "result": {"type": "string"}
            },
            "required": ["action", "result"]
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
    logger.info(f"Executing memory tool {tool} with params {params}")
    
    cursor = sql_conn.cursor()
    try:
        if tool == "remember":
            key = params.get("key")
            value = params.get("value")
            category = params.get("category")
            mem_id = str(uuid.uuid4())
            
            # Save to SQLite
            cursor.execute("INSERT INTO facts (id, category, key, value) VALUES (?, ?, ?, ?)",
                           (mem_id, category, key, value))
            sql_conn.commit()

            # Save to Chroma for semantic recall
            doc_text = f"{key}: {value} (Category: {category})"
            mem_collection.add(
                documents=[doc_text],
                metadatas=[{"category": category, "key": key}],
                ids=[mem_id]
            )
            return {"status": "success", "memory_id": mem_id}

        elif tool == "recall":
            query = params.get("query")
            limit = params.get("limit", 5)
            
            # Query chroma
            results = mem_collection.query(
                query_texts=[query],
                n_results=limit
            )
            
            memories = []
            if results["ids"] and len(results["ids"]) > 0:
                for i in range(len(results["ids"][0])):
                    memories.append({
                        "id": results["ids"][0][i],
                        "memory": results["documents"][0][i],
                        "metadata": results["metadatas"][0][i]
                    })
            
            return {"status": "success", "results": memories}

        elif tool == "get_contacts":
            cursor.execute("SELECT id, name, info FROM contacts")
            rows = cursor.fetchall()
            contacts = []
            for r in rows:
                try:
                    info_dict = json.loads(r[2])
                except Exception:
                    info_dict = r[2]
                contacts.append({"id": r[0], "name": r[1], "info": info_dict})
            return {"status": "success", "contacts": contacts}

        elif tool == "add_contact":
            name = params.get("name")
            info = params.get("info")
            info_str = json.dumps(info)
            contact_id = str(uuid.uuid4())
            
            # check if exists
            cursor.execute("SELECT id FROM contacts WHERE name = ?", (name,))
            existing = cursor.fetchone()
            if existing:
                cursor.execute("UPDATE contacts SET info = ? WHERE name = ?", (info_str, name))
                contact_id = existing[0]
            else:
                cursor.execute("INSERT INTO contacts (id, name, info) VALUES (?, ?, ?)",
                               (contact_id, name, info_str))
            sql_conn.commit()
            
            return {"status": "success", "contact_id": contact_id, "name": name}

        elif tool == "get_preferences":
            cursor.execute("SELECT key, value FROM facts WHERE category = 'preference'")
            rows = cursor.fetchall()
            prefs = {r[0]: r[1] for r in rows}
            return {"status": "success", "preferences": prefs}

        elif tool == "log_action":
            action = params.get("action")
            result = params.get("result")
            log_id = str(uuid.uuid4())
            
            cursor.execute("INSERT INTO action_log (id, action, result) VALUES (?, ?, ?)",
                           (log_id, action, result))
            sql_conn.commit()
            return {"status": "success", "log_id": log_id}
            
        else:
            raise HTTPException(status_code=400, detail=f"Unknown tool: {tool}")
            
    except Exception as e:
        logger.error(f"Error executing {tool}: {e}")
        sql_conn.rollback() # in case of SQL error
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8006)
