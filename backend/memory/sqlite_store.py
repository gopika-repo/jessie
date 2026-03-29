"""
NOVA — SQLite Structured Memory Store
Stores contacts, preferences, and structured data.
"""

import aiosqlite
from typing import List, Optional
from config import settings
from utils.logger import setup_logger

logger = setup_logger(__name__)

INIT_SQL = """
CREATE TABLE IF NOT EXISTS memories (
    id TEXT PRIMARY KEY,
    content TEXT NOT NULL,
    category TEXT NOT NULL DEFAULT 'general',
    metadata TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_memories_category ON memories(category);
CREATE INDEX IF NOT EXISTS idx_memories_created ON memories(created_at);

CREATE TABLE IF NOT EXISTS contacts (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    phone TEXT,
    email TEXT,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS preferences (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
"""


class SQLiteStore:
    """SQLite store for structured data (contacts, preferences, etc.)."""

    def __init__(self):
        self.db_path = settings.SQLITE_DB_PATH
        self._initialized = False

    async def initialize(self):
        """Create tables if they don't exist."""
        async with aiosqlite.connect(self.db_path) as db:
            await db.executescript(INIT_SQL)
            await db.commit()
        self._initialized = True
        logger.info(f"SQLite initialized: {self.db_path}")

    async def _ensure_init(self):
        if not self._initialized:
            await self.initialize()

    async def insert_memory(self, memory_id: str, content: str, category: str, metadata: str = "{}"):
        """Insert a memory record."""
        await self._ensure_init()
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "INSERT OR REPLACE INTO memories (id, content, category, metadata) VALUES (?, ?, ?, ?)",
                (memory_id, content, category, metadata),
            )
            await db.commit()

    async def get_memories(self, category: str = None, limit: int = 50) -> List[dict]:
        """Retrieve memories, optionally filtered by category."""
        await self._ensure_init()
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            if category:
                cursor = await db.execute(
                    "SELECT * FROM memories WHERE category = ? ORDER BY created_at DESC LIMIT ?",
                    (category, limit),
                )
            else:
                cursor = await db.execute(
                    "SELECT * FROM memories ORDER BY created_at DESC LIMIT ?", (limit,)
                )
            rows = await cursor.fetchall()
            return [dict(row) for row in rows]

    async def delete_memory(self, memory_id: str):
        """Delete a memory by ID."""
        await self._ensure_init()
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("DELETE FROM memories WHERE id = ?", (memory_id,))
            await db.commit()

    async def set_preference(self, key: str, value: str):
        """Set a user preference."""
        await self._ensure_init()
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "INSERT OR REPLACE INTO preferences (key, value) VALUES (?, ?)",
                (key, value),
            )
            await db.commit()

    async def get_preference(self, key: str) -> Optional[str]:
        """Get a user preference value."""
        await self._ensure_init()
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute("SELECT value FROM preferences WHERE key = ?", (key,))
            row = await cursor.fetchone()
            return row[0] if row else None
