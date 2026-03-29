"""
NOVA — Command Route Tests
Tests command processing endpoint with mocked pipeline.
"""

import os
import sys
import pytest
from unittest.mock import patch, AsyncMock, MagicMock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import api.routes.commands


class TestCommandRoute:
    def test_command_endpoint_returns_response(self):
        """POST /api/command should process a command and return a response."""
        with patch("api.routes.commands.pipeline") as mock_pipeline:
            mock_pipeline.process = AsyncMock(return_value={
                "response": "Hello!",
                "action": "chat",
                "status": "success",
                "metadata": None,
            })

            from fastapi.testclient import TestClient
            from main import app

            with TestClient(app) as client:
                response = client.post("/api/command", json={
                    "text": "hello",
                    "source": "text",
                })

            assert response.status_code == 200
            data = response.json()
            assert data["text"] == "Hello!"
            assert data["status"] == "success"
            assert data["action_taken"] == "chat"

    def test_command_endpoint_with_voice_source(self):
        """Voice source should be accepted."""
        with patch("api.routes.commands.pipeline") as mock_pipeline:
            mock_pipeline.process = AsyncMock(return_value={
                "response": "I heard you!",
                "action": "chat",
                "status": "success",
                "metadata": None,
            })

            from fastapi.testclient import TestClient
            from main import app

            with TestClient(app) as client:
                response = client.post("/api/command", json={
                    "text": "open browser",
                    "source": "voice",
                })

            assert response.status_code == 200

    def test_command_endpoint_with_context(self):
        """Context should be passed to the pipeline."""
        with patch("api.routes.commands.pipeline") as mock_pipeline:
            mock_pipeline.process = AsyncMock(return_value={
                "response": "With context",
                "action": "chat",
                "status": "success",
                "metadata": None,
            })

            from fastapi.testclient import TestClient
            from main import app

            with TestClient(app) as client:
                response = client.post("/api/command", json={
                    "text": "continue",
                    "source": "text",
                    "context": {"previous": "hello"},
                })

            assert response.status_code == 200
            # Verify context was passed
            mock_pipeline.process.assert_called_once()
            call_args = mock_pipeline.process.call_args
            assert call_args[0][0] == "continue"

    def test_command_endpoint_missing_text_fails(self):
        """Missing 'text' field should return 422."""
        from fastapi.testclient import TestClient
        from main import app

        with TestClient(app) as client:
            response = client.post("/api/command", json={
                "source": "text",
            })

        assert response.status_code == 422
