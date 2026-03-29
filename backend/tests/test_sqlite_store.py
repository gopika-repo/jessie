"""
NOVA — SQLiteStore Tests
Tests structured memory CRUD using a real in-memory SQLite database.
"""

import os
import sys
import pytest
from unittest.mock import patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


import tempfile

@pytest.fixture
def sqlite_store():
    """Create a SQLiteStore pointing to an in-memory database."""
    from memory.sqlite_store import SQLiteStore

    fd, path = tempfile.mkstemp(suffix=".db")
    os.close(fd)
    
    store = SQLiteStore()
    store.db_path = path
    store._initialized = False
    
    yield store
    
    try:
        os.remove(path)
    except OSError:
        pass


class TestSQLiteStoreInitialize:
    @pytest.mark.asyncio
    async def test_initialize_creates_tables(self, sqlite_store):
        """initialize() should create memories, contacts, preferences tables."""
        await sqlite_store.initialize()
        assert sqlite_store._initialized is True

    @pytest.mark.asyncio
    async def test_ensure_init_auto_initializes(self, sqlite_store):
        """_ensure_init() should call initialize() if not already done."""
        assert sqlite_store._initialized is False
        await sqlite_store._ensure_init()
        assert sqlite_store._initialized is True


class TestSQLiteStoreMemoryCRUD:
    @pytest.mark.asyncio
    async def test_insert_and_get_memory(self, sqlite_store):
        """Should insert a memory and retrieve it."""
        await sqlite_store.insert_memory("m1", "Remember this", "general", '{"key": "val"}')
        memories = await sqlite_store.get_memories()

        assert len(memories) >= 1
        found = [m for m in memories if m["id"] == "m1"]
        assert len(found) == 1
        assert found[0]["content"] == "Remember this"
        assert found[0]["category"] == "general"

    @pytest.mark.asyncio
    async def test_insert_multiple_memories(self, sqlite_store):
        """Should retrieve multiple inserted memories."""
        await sqlite_store.insert_memory("m1", "First", "general")
        await sqlite_store.insert_memory("m2", "Second", "habit")
        await sqlite_store.insert_memory("m3", "Third", "contact")

        memories = await sqlite_store.get_memories()
        assert len(memories) == 3

    @pytest.mark.asyncio
    async def test_get_memories_with_category_filter(self, sqlite_store):
        """get_memories(category=...) should filter by category."""
        await sqlite_store.insert_memory("m1", "General note", "general")
        await sqlite_store.insert_memory("m2", "A habit", "habit")
        await sqlite_store.insert_memory("m3", "Another general", "general")

        general_memories = await sqlite_store.get_memories(category="general")
        assert len(general_memories) == 2
        for m in general_memories:
            assert m["category"] == "general"

    @pytest.mark.asyncio
    async def test_get_memories_with_limit(self, sqlite_store):
        """Limit parameter should cap results."""
        for i in range(10):
            await sqlite_store.insert_memory(f"m{i}", f"Content {i}", "general")

        memories = await sqlite_store.get_memories(limit=3)
        assert len(memories) == 3

    @pytest.mark.asyncio
    async def test_delete_memory(self, sqlite_store):
        """delete_memory should remove the record."""
        await sqlite_store.insert_memory("m1", "To delete", "general")
        await sqlite_store.delete_memory("m1")

        memories = await sqlite_store.get_memories()
        found = [m for m in memories if m["id"] == "m1"]
        assert len(found) == 0

    @pytest.mark.asyncio
    async def test_delete_nonexistent_memory(self, sqlite_store):
        """Deleting a non-existent ID should not raise."""
        await sqlite_store.delete_memory("nonexistent-id")

    @pytest.mark.asyncio
    async def test_insert_or_replace(self, sqlite_store):
        """Inserting with same ID should replace content."""
        await sqlite_store.insert_memory("m1", "Original", "general")
        await sqlite_store.insert_memory("m1", "Updated", "general")

        memories = await sqlite_store.get_memories()
        found = [m for m in memories if m["id"] == "m1"]
        assert len(found) == 1
        assert found[0]["content"] == "Updated"


class TestSQLiteStorePreferences:
    @pytest.mark.asyncio
    async def test_set_and_get_preference(self, sqlite_store):
        """Should store and retrieve a preference."""
        await sqlite_store.set_preference("theme", "dark")
        value = await sqlite_store.get_preference("theme")
        assert value == "dark"

    @pytest.mark.asyncio
    async def test_get_nonexistent_preference(self, sqlite_store):
        """Non-existent preference should return None."""
        value = await sqlite_store.get_preference("nonexistent")
        assert value is None

    @pytest.mark.asyncio
    async def test_set_preference_overwrite(self, sqlite_store):
        """Setting same key again should overwrite."""
        await sqlite_store.set_preference("lang", "en")
        await sqlite_store.set_preference("lang", "fr")
        value = await sqlite_store.get_preference("lang")
        assert value == "fr"
