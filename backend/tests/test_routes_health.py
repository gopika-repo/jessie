"""
NOVA — Health Route Tests
Tests the health check API endpoint.
"""

import os
import sys
import pytest
from unittest.mock import patch, AsyncMock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))


class TestHealthRoute:
    def test_health_check_returns_200(self):
        """GET /api/health should return 200 with health status."""
        from fastapi.testclient import TestClient
        from main import app

        with TestClient(app) as client:
            response = client.get("/api/health")

        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"
        assert data["service"] == "nova-backend"
        assert data["version"] == "1.0.0"

    def test_root_endpoint(self):
        """GET / should return service info."""
        from fastapi.testclient import TestClient
        from main import app

        with TestClient(app) as client:
            response = client.get("/")

        assert response.status_code == 200
        data = response.json()
        assert data["name"] == "NOVA"
        assert data["version"] == "1.0.0"
        assert data["status"] == "operational"
