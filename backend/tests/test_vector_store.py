"""
NOVA — VectorStore Tests
Tests ChromaDB vector store with mocked client.
"""

import os
import sys
import pytest
from unittest.mock import MagicMock, AsyncMock, patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from memory.vector_store import VectorStore


@pytest.fixture
def vector_store_with_mock_collection():
    """Create a VectorStore with a mocked ChromaDB collection."""
    store = VectorStore()
    store.client = MagicMock()
    store.collection = MagicMock()
    return store


class TestVectorStoreInit:
    def test_init_defaults(self):
        store = VectorStore()
        assert store.client is None
        assert store.collection is None

    def test_init_reads_settings(self):
        store = VectorStore()
        assert store.host is not None
        assert store.port is not None
        assert store.collection_name is not None


class TestVectorStoreAdd:
    @pytest.mark.asyncio
    async def test_add_calls_collection_add(self, vector_store_with_mock_collection):
        """add() should call collection.add() with correct params."""
        store = vector_store_with_mock_collection
        await store.add("doc-1", "Test content", {"category": "general"})

        store.collection.add.assert_called_once_with(
            ids=["doc-1"],
            documents=["Test content"],
            metadatas=[{"category": "general"}],
        )

    @pytest.mark.asyncio
    async def test_add_with_empty_metadata(self, vector_store_with_mock_collection):
        """add() with None metadata should use empty dict."""
        store = vector_store_with_mock_collection
        await store.add("doc-2", "Content", None)

        store.collection.add.assert_called_once_with(
            ids=["doc-2"],
            documents=["Content"],
            metadatas=[{}],
        )

    @pytest.mark.asyncio
    async def test_add_initializes_when_collection_is_none(self):
        """add() should initialize if collection is None."""
        store = VectorStore()
        store.collection = None

        with patch.object(store, "initialize", new_callable=AsyncMock) as mock_init:
            # After initialize, set a mock collection
            async def init_side_effect():
                store.collection = MagicMock()

            mock_init.side_effect = init_side_effect
            await store.add("doc-1", "content")
            mock_init.assert_called_once()


class TestVectorStoreSearch:
    @pytest.mark.asyncio
    async def test_search_returns_parsed_results(self, vector_store_with_mock_collection):
        """search() should parse ChromaDB query results."""
        store = vector_store_with_mock_collection
        store.collection.query.return_value = {
            "ids": [["id1", "id2"]],
            "documents": [["doc1 content", "doc2 content"]],
            "metadatas": [[{"cat": "a"}, {"cat": "b"}]],
            "distances": [[0.1, 0.5]],
        }

        results = await store.search("test query", n_results=5)

        assert len(results) == 2
        assert results[0]["id"] == "id1"
        assert results[0]["content"] == "doc1 content"
        assert results[0]["metadata"] == {"cat": "a"}
        assert results[0]["score"] == 0.1
        assert results[1]["id"] == "id2"

    @pytest.mark.asyncio
    async def test_search_calls_query(self, vector_store_with_mock_collection):
        """search() should call collection.query() with correct args."""
        store = vector_store_with_mock_collection
        store.collection.query.return_value = {
            "ids": [[]], "documents": [[]], "metadatas": [[]], "distances": [[]],
        }

        await store.search("hello", n_results=3)

        store.collection.query.assert_called_once_with(
            query_texts=["hello"],
            n_results=3,
        )

    @pytest.mark.asyncio
    async def test_search_empty_results(self, vector_store_with_mock_collection):
        """search() with no results should return empty list."""
        store = vector_store_with_mock_collection
        store.collection.query.return_value = {
            "ids": [[]], "documents": [[]], "metadatas": [[]], "distances": [[]],
        }

        results = await store.search("nonexistent")
        assert results == []


class TestVectorStoreDelete:
    @pytest.mark.asyncio
    async def test_delete_calls_collection_delete(self, vector_store_with_mock_collection):
        """delete() should call collection.delete() with the ID."""
        store = vector_store_with_mock_collection
        await store.delete("doc-1")

        store.collection.delete.assert_called_once_with(ids=["doc-1"])


class TestVectorStoreListAll:
    @pytest.mark.asyncio
    async def test_list_all_returns_items(self, vector_store_with_mock_collection):
        """list_all() should parse collection.get() results."""
        store = vector_store_with_mock_collection
        store.collection.get.return_value = {
            "ids": ["id1", "id2"],
            "documents": ["content1", "content2"],
            "metadatas": [{"cat": "a"}, {"cat": "b"}],
        }

        results = await store.list_all(limit=10)

        assert len(results) == 2
        assert results[0]["id"] == "id1"
        assert results[0]["content"] == "content1"

    @pytest.mark.asyncio
    async def test_list_all_calls_collection_get(self, vector_store_with_mock_collection):
        store = vector_store_with_mock_collection
        store.collection.get.return_value = {"ids": [], "documents": [], "metadatas": []}

        await store.list_all(limit=25)

        store.collection.get.assert_called_once_with(limit=25)
