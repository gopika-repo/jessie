"""
NOVA — AmbientService Tests
Tests time-based suggestion generation.
"""

import os
import sys
import pytest
from unittest.mock import patch
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from services.ambient_service import AmbientService


class TestAmbientServiceMorningSuggestions:
    @pytest.mark.asyncio
    async def test_morning_suggestion_at_7am(self):
        """Between 6-9 AM, should suggest checking emails."""
        with patch("services.ambient_service.datetime") as mock_dt:
            mock_dt.now.return_value = datetime(2026, 3, 22, 7, 0, 0)
            service = AmbientService()
            suggestions = await service.get_suggestions()

            assert len(suggestions) >= 1
            assert any("morning" in s["text"].lower() or "email" in s["text"].lower() for s in suggestions)

    @pytest.mark.asyncio
    async def test_morning_suggestion_at_6am(self):
        """Boundary: 6 AM should trigger morning suggestion."""
        with patch("services.ambient_service.datetime") as mock_dt:
            mock_dt.now.return_value = datetime(2026, 3, 22, 6, 0, 0)
            service = AmbientService()
            suggestions = await service.get_suggestions()

            assert len(suggestions) >= 1

    @pytest.mark.asyncio
    async def test_morning_suggestion_at_9am(self):
        """Boundary: 9 AM should still trigger morning suggestion."""
        with patch("services.ambient_service.datetime") as mock_dt:
            mock_dt.now.return_value = datetime(2026, 3, 22, 9, 0, 0)
            service = AmbientService()
            suggestions = await service.get_suggestions()

            assert len(suggestions) >= 1


class TestAmbientServiceLunchSuggestions:
    @pytest.mark.asyncio
    async def test_lunch_suggestion_at_noon(self):
        """Between 12-1 PM, should suggest ordering food."""
        with patch("services.ambient_service.datetime") as mock_dt:
            mock_dt.now.return_value = datetime(2026, 3, 22, 12, 30, 0)
            service = AmbientService()
            suggestions = await service.get_suggestions()

            assert len(suggestions) >= 1
            assert any("lunch" in s["text"].lower() or "food" in s["text"].lower() for s in suggestions)


class TestAmbientServiceEveningSuggestions:
    @pytest.mark.asyncio
    async def test_evening_suggestion_at_5pm(self):
        """Between 5-6 PM, should suggest day summary."""
        with patch("services.ambient_service.datetime") as mock_dt:
            mock_dt.now.return_value = datetime(2026, 3, 22, 17, 30, 0)
            service = AmbientService()
            suggestions = await service.get_suggestions()

            assert len(suggestions) >= 1
            assert any("summarize" in s["text"].lower() or "end" in s["text"].lower() for s in suggestions)


class TestAmbientServiceOffPeakHours:
    @pytest.mark.asyncio
    async def test_no_suggestions_at_3am(self):
        """Middle of the night should return no suggestions."""
        with patch("services.ambient_service.datetime") as mock_dt:
            mock_dt.now.return_value = datetime(2026, 3, 22, 3, 0, 0)
            service = AmbientService()
            suggestions = await service.get_suggestions()

            assert suggestions == []

    @pytest.mark.asyncio
    async def test_no_suggestions_at_10am(self):
        """10 AM is between morning and lunch — no suggestions."""
        with patch("services.ambient_service.datetime") as mock_dt:
            mock_dt.now.return_value = datetime(2026, 3, 22, 10, 0, 0)
            service = AmbientService()
            suggestions = await service.get_suggestions()

            assert suggestions == []

    @pytest.mark.asyncio
    async def test_no_suggestions_at_3pm(self):
        """3 PM is between lunch and evening — no suggestions."""
        with patch("services.ambient_service.datetime") as mock_dt:
            mock_dt.now.return_value = datetime(2026, 3, 22, 15, 0, 0)
            service = AmbientService()
            suggestions = await service.get_suggestions()

            assert suggestions == []

    @pytest.mark.asyncio
    async def test_no_suggestions_at_11pm(self):
        """11 PM — no suggestions."""
        with patch("services.ambient_service.datetime") as mock_dt:
            mock_dt.now.return_value = datetime(2026, 3, 22, 23, 0, 0)
            service = AmbientService()
            suggestions = await service.get_suggestions()

            assert suggestions == []


class TestAmbientServiceSuggestionStructure:
    @pytest.mark.asyncio
    async def test_suggestion_has_required_keys(self):
        """Each suggestion should have icon, text, and action."""
        with patch("services.ambient_service.datetime") as mock_dt:
            mock_dt.now.return_value = datetime(2026, 3, 22, 7, 0, 0)
            service = AmbientService()
            suggestions = await service.get_suggestions()

            for s in suggestions:
                assert "icon" in s
                assert "text" in s
                assert "action" in s
                assert isinstance(s["action"], dict)
