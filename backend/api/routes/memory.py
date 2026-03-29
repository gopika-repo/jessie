"""
NOVA — Memory CRUD Routes
Manages persistent memory (contacts, preferences, habits).
"""

from fastapi import APIRouter, Query
from pydantic import BaseModel
from typing import Optional, List

from memory.memory_manager import MemoryManager
from utils.logger import setup_logger

router = APIRouter()
logger = setup_logger(__name__)
memory_mgr = MemoryManager()


class MemoryEntry(BaseModel):
    """A single memory record."""
    content: str
    category: str = "general"  # contact | preference | habit | general
    metadata: Optional[dict] = None


class MemorySearchResult(BaseModel):
    """Search result from vector memory."""
    id: str
    content: str
    category: str
    score: float
    metadata: Optional[dict] = None


@router.post("/memory", response_model=dict)
async def add_memory(entry: MemoryEntry):
    """Store a new memory entry."""
    logger.info(f"Adding memory: {entry.category} — {entry.content[:50]}")
    result = await memory_mgr.add(entry.content, entry.category, entry.metadata)
    return {"status": "stored", "id": result}


@router.get("/memory/search", response_model=List[MemorySearchResult])
async def search_memory(q: str = Query(..., min_length=1)):
    """Search memories by semantic similarity."""
    logger.info(f"Memory search: {q}")
    results = await memory_mgr.search(q)
    return results


@router.get("/memory/all", response_model=List[MemorySearchResult])
async def list_all_memories(limit: int = Query(default=50, le=200)):
    """List all stored memories."""
    return await memory_mgr.list_all(limit=limit)


@router.delete("/memory/{memory_id}")
async def delete_memory(memory_id: str):
    """Delete a specific memory by ID."""
    await memory_mgr.delete(memory_id)
    return {"status": "deleted", "id": memory_id}
