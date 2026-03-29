"""
NOVA — Memory Route Tests
Tests memory CRUD API endpoints with mocked MemoryManager.
"""

import os
import sys
import pytest
from unittest.mock import patch, AsyncMock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import api.routes.memory


class TestMemoryRouteAdd:
    def test_add_memory(self):
        """POST /api/memory should store a memory entry."""
        with patch("api.routes.memory.memory_mgr") as mock_mgr:
            mock_mgr.add = AsyncMock(return_value="test-uuid-123")

            from fastapi.testclient import TestClient
            from main import app

            with TestClient(app) as client:
                response = client.post("/api/memory", json={
                    "content": "Remember to buy milk",
                    "category": "general",
                })

            assert response.status_code == 200
            data = response.json()
            assert data["status"] == "stored"
            assert data["id"] == "test-uuid-123"

    def test_add_memory_with_metadata(self):
        """POST /api/memory with metadata."""
        with patch("api.routes.memory.memory_mgr") as mock_mgr:
            mock_mgr.add = AsyncMock(return_value="test-uuid-456")

            from fastapi.testclient import TestClient
            from main import app

            with TestClient(app) as client:
                response = client.post("/api/memory", json={
                    "content": "John's phone: 555-0123",
                    "category": "contact",
                    "metadata": {"name": "John"},
                })

            assert response.status_code == 200


class TestMemoryRouteSearch:
    def test_search_memory(self):
        """GET /api/memory/search should return search results."""
        with patch("api.routes.memory.memory_mgr") as mock_mgr:
            mock_mgr.search = AsyncMock(return_value=[
                {
                    "id": "id1",
                    "content": "Test result",
                    "category": "general",
                    "score": 0.95,
                    "metadata": {},
                }
            ])

            from fastapi.testclient import TestClient
            from main import app

            with TestClient(app) as client:
                response = client.get("/api/memory/search?q=test")

            assert response.status_code == 200
            data = response.json()
            assert len(data) == 1
            assert data[0]["id"] == "id1"
            assert data[0]["score"] == 0.95

    def test_search_memory_requires_query(self):
        """GET /api/memory/search without q param should return 422."""
        from fastapi.testclient import TestClient
        from main import app

        with TestClient(app) as client:
            response = client.get("/api/memory/search")

        assert response.status_code == 422


class TestMemoryRouteListAll:
    def test_list_all_memories(self):
        """GET /api/memory/all should return all memories."""
        with patch("api.routes.memory.memory_mgr") as mock_mgr:
            mock_mgr.list_all = AsyncMock(return_value=[
                {
                    "id": "id1",
                    "content": "First",
                    "category": "general",
                    "score": 1.0,
                    "metadata": {},
                },
                {
                    "id": "id2",
                    "content": "Second",
                    "category": "habit",
                    "score": 1.0,
                    "metadata": {},
                },
            ])

            from fastapi.testclient import TestClient
            from main import app

            with TestClient(app) as client:
                response = client.get("/api/memory/all")

            assert response.status_code == 200
            data = response.json()
            assert len(data) == 2

    def test_list_all_with_limit(self):
        """GET /api/memory/all?limit=1 should respect limit."""
        with patch("api.routes.memory.memory_mgr") as mock_mgr:
            mock_mgr.list_all = AsyncMock(return_value=[
                {"id": "id1", "content": "One", "category": "general", "score": 1.0, "metadata": {}},
            ])

            from fastapi.testclient import TestClient
            from main import app

            with TestClient(app) as client:
                response = client.get("/api/memory/all?limit=1")

            assert response.status_code == 200
            mock_mgr.list_all.assert_called_once()


class TestMemoryRouteDelete:
    def test_delete_memory(self):
        """DELETE /api/memory/{id} should delete and return confirmation."""
        with patch("api.routes.memory.memory_mgr") as mock_mgr:
            mock_mgr.delete = AsyncMock()

            from fastapi.testclient import TestClient
            from main import app

            with TestClient(app) as client:
                response = client.delete("/api/memory/test-id-123")

            assert response.status_code == 200
            data = response.json()
            assert data["status"] == "deleted"
            assert data["id"] == "test-id-123"
            mock_mgr.delete.assert_called_once_with("test-id-123")
