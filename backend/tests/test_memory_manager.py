"""
NOVA — MemoryManager Tests
Tests the unified memory API with both stores mocked.
"""

import os
import sys
import json
import pytest
from unittest.mock import AsyncMock, patch, MagicMock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from memory.memory_manager import MemoryManager


@pytest.fixture
def memory_manager_with_mocks():
    """Create a MemoryManager with mocked vector and sqlite stores."""
    mgr = MemoryManager()
    mgr.vector = AsyncMock()
    mgr.sqlite = AsyncMock()
    return mgr


class TestMemoryManagerAdd:
    @pytest.mark.asyncio
    async def test_add_stores_in_both(self, memory_manager_with_mocks):
        """add() should store in both vector and sqlite."""
        mgr = memory_manager_with_mocks
        memory_id = await mgr.add("Test content", category="general")

        assert memory_id is not None
        mgr.vector.add.assert_called_once()
        mgr.sqlite.insert_memory.assert_called_once()

    @pytest.mark.asyncio
    async def test_add_passes_content_to_vector(self, memory_manager_with_mocks):
        """Vector store should receive the content."""
        mgr = memory_manager_with_mocks
        await mgr.add("My content", category="habit")

        call_args = mgr.vector.add.call_args[0]
        assert call_args[1] == "My content"  # content is second arg

    @pytest.mark.asyncio
    async def test_add_passes_category_in_metadata(self, memory_manager_with_mocks):
        """Category should be added to metadata."""
        mgr = memory_manager_with_mocks
        await mgr.add("Content", category="contact", metadata={"name": "John"})

        meta = mgr.vector.add.call_args[0][2]
        assert meta["category"] == "contact"
        assert meta["name"] == "John"

    @pytest.mark.asyncio
    async def test_add_generates_uuid(self, memory_manager_with_mocks):
        """Each add should generate a unique UUID."""
        mgr = memory_manager_with_mocks
        id1 = await mgr.add("First")
        id2 = await mgr.add("Second")

        assert id1 != id2
        assert len(id1) == 36  # UUID format

    @pytest.mark.asyncio
    async def test_add_with_none_metadata(self, memory_manager_with_mocks):
        """None metadata should default to empty dict + category."""
        mgr = memory_manager_with_mocks
        await mgr.add("Content", metadata=None)

        meta = mgr.vector.add.call_args[0][2]
        assert "category" in meta


class TestMemoryManagerSearch:
    @pytest.mark.asyncio
    async def test_search_delegates_to_vector(self, memory_manager_with_mocks):
        """search() should call vector.search() and format results."""
        mgr = memory_manager_with_mocks
        mgr.vector.search.return_value = [
            {
                "id": "id1",
                "content": "Test",
                "metadata": {"category": "general"},
                "score": 0.95,
            }
        ]

        results = await mgr.search("test query", n_results=5)

        mgr.vector.search.assert_called_once_with("test query", 5)
        assert len(results) == 1
        assert results[0]["id"] == "id1"
        assert results[0]["category"] == "general"
        assert results[0]["score"] == 0.95

    @pytest.mark.asyncio
    async def test_search_empty_results(self, memory_manager_with_mocks):
        mgr = memory_manager_with_mocks
        mgr.vector.search.return_value = []

        results = await mgr.search("nothing")
        assert results == []


class TestMemoryManagerListAll:
    @pytest.mark.asyncio
    async def test_list_all_delegates_to_sqlite(self, memory_manager_with_mocks):
        """list_all() should call sqlite.get_memories()."""
        mgr = memory_manager_with_mocks
        mgr.sqlite.get_memories.return_value = [
            {
                "id": "id1",
                "content": "Test",
                "category": "general",
                "metadata": '{"key": "val"}',
            }
        ]

        results = await mgr.list_all(limit=10)

        mgr.sqlite.get_memories.assert_called_once_with(limit=10)
        assert len(results) == 1
        assert results[0]["id"] == "id1"
        assert results[0]["metadata"] == {"key": "val"}
        assert results[0]["score"] == 1.0


class TestMemoryManagerDelete:
    @pytest.mark.asyncio
    async def test_delete_removes_from_both(self, memory_manager_with_mocks):
        """delete() should remove from both vector and sqlite."""
        mgr = memory_manager_with_mocks
        await mgr.delete("test-id")

        mgr.vector.delete.assert_called_once_with("test-id")
        mgr.sqlite.delete_memory.assert_called_once_with("test-id")
