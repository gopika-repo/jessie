"""
NOVA — Unified Memory Manager
Combines vector (ChromaDB) and structured (SQLite) memory.
"""

import uuid
import json
from typing import List, Optional
from memory.vector_store import VectorStore
from memory.sqlite_store import SQLiteStore
from utils.logger import setup_logger

logger = setup_logger(__name__)


class MemoryManager:
    """Unified memory API combining vector and structured stores."""

    def __init__(self):
        self.vector = VectorStore()
        self.sqlite = SQLiteStore()

    async def add(self, content: str, category: str = "general", metadata: dict = None) -> str:
        """
        Add a memory to both vector and structured stores.

        Returns:
            The generated memory ID.
        """
        memory_id = str(uuid.uuid4())
        meta = metadata or {}
        meta["category"] = category

        # Store in vector DB for semantic search
        await self.vector.add(memory_id, content, meta)

        # Store in SQLite for structured queries
        await self.sqlite.insert_memory(memory_id, content, category, json.dumps(meta))

        logger.info(f"Memory stored: {memory_id} ({category})")
        return memory_id

    async def search(self, query: str, n_results: int = 10) -> List[dict]:
        """Semantic search across memories."""
        results = await self.vector.search(query, n_results)
        return [
            {
                "id": r["id"],
                "content": r["content"],
                "category": r.get("metadata", {}).get("category", "general"),
                "score": r.get("score", 0),
                "metadata": r.get("metadata"),
            }
            for r in results
        ]

    async def list_all(self, limit: int = 50) -> List[dict]:
        """List all memories from SQLite."""
        rows = await self.sqlite.get_memories(limit=limit)
        return [
            {
                "id": r["id"],
                "content": r["content"],
                "category": r["category"],
                "score": 1.0,
                "metadata": json.loads(r.get("metadata", "{}")),
            }
            for r in rows
        ]

    async def delete(self, memory_id: str):
        """Delete from both stores."""
        await self.vector.delete(memory_id)
        await self.sqlite.delete_memory(memory_id)
        logger.info(f"Memory deleted: {memory_id}")
