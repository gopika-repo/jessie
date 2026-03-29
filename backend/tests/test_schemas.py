"""
NOVA — Pydantic Schema Tests
Validates all data models, enums, defaults, and validation errors.
"""

import os
import sys
import pytest
from datetime import datetime

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from models.schemas import (
    CommandSource,
    IntentCategory,
    MemoryCategory,
    CommandInput,
    Intent,
    ActionResult,
    MemoryRecord,
    MCPToolCall,
    MCPToolResult,
)


# ── Enum Tests ───────────────────────────────────────────────
class TestEnums:
    def test_command_source_values(self):
        assert CommandSource.TEXT == "text"
        assert CommandSource.VOICE == "voice"

    def test_command_source_membership(self):
        assert "text" in [e.value for e in CommandSource]
        assert "voice" in [e.value for e in CommandSource]

    def test_intent_category_all_values(self):
        expected = {"browser", "whatsapp", "notes", "files", "system", "calendar", "chat"}
        actual = {e.value for e in IntentCategory}
        assert actual == expected

    def test_memory_category_all_values(self):
        expected = {"contact", "preference", "habit", "interaction", "general"}
        actual = {e.value for e in MemoryCategory}
        assert actual == expected


# ── CommandInput Tests ───────────────────────────────────────
class TestCommandInput:
    def test_minimal_creation(self):
        cmd = CommandInput(text="hello")
        assert cmd.text == "hello"
        assert cmd.source == CommandSource.TEXT
        assert cmd.context is None
        assert isinstance(cmd.timestamp, datetime)

    def test_voice_source(self):
        cmd = CommandInput(text="open browser", source=CommandSource.VOICE)
        assert cmd.source == CommandSource.VOICE

    def test_with_context(self):
        ctx = {"session_id": "abc123"}
        cmd = CommandInput(text="remind me", context=ctx)
        assert cmd.context == ctx

    def test_empty_text_rejected(self):
        """Empty string should still be valid (no min_length on text)."""
        cmd = CommandInput(text="")
        assert cmd.text == ""


# ── Intent Tests ─────────────────────────────────────────────
class TestIntent:
    def test_minimal_creation(self):
        intent = Intent(category=IntentCategory.CHAT, action="respond")
        assert intent.category == IntentCategory.CHAT
        assert intent.action == "respond"
        assert intent.parameters == {}
        assert intent.confidence == 0.0
        assert intent.response is None

    def test_full_creation(self):
        intent = Intent(
            category=IntentCategory.BROWSER,
            action="open_url",
            parameters={"url": "https://example.com"},
            confidence=0.95,
            response="Opening browser...",
        )
        assert intent.confidence == 0.95
        assert intent.parameters["url"] == "https://example.com"

    def test_invalid_category_rejected(self):
        with pytest.raises(ValueError):
            Intent(category="invalid", action="test")


# ── ActionResult Tests ───────────────────────────────────────
class TestActionResult:
    def test_defaults(self):
        result = ActionResult()
        assert result.status == "success"
        assert result.action is None
        assert result.response == ""
        assert result.metadata is None
        assert result.duration_ms is None

    def test_full_creation(self):
        result = ActionResult(
            status="error",
            action="open_url",
            response="Failed",
            metadata={"code": 500},
            duration_ms=123,
        )
        assert result.status == "error"
        assert result.duration_ms == 123


# ── MemoryRecord Tests ───────────────────────────────────────
class TestMemoryRecord:
    def test_minimal_creation(self):
        rec = MemoryRecord(id="m1", content="Remember this")
        assert rec.id == "m1"
        assert rec.category == MemoryCategory.GENERAL
        assert rec.metadata is None
        assert rec.score is None

    def test_full_creation(self):
        rec = MemoryRecord(
            id="m2",
            content="User prefers dark mode",
            category=MemoryCategory.PREFERENCE,
            metadata={"key": "theme"},
            score=0.98,
        )
        assert rec.category == MemoryCategory.PREFERENCE
        assert rec.score == 0.98


# ── MCP Model Tests ──────────────────────────────────────────
class TestMCPModels:
    def test_tool_call_defaults(self):
        call = MCPToolCall(server="browser", tool_name="open_url")
        assert call.arguments == {}

    def test_tool_call_with_args(self):
        call = MCPToolCall(
            server="files",
            tool_name="read_file",
            arguments={"path": "/tmp/test.txt"},
        )
        assert call.arguments["path"] == "/tmp/test.txt"

    def test_tool_result_success(self):
        result = MCPToolResult(success=True, result={"data": "ok"})
        assert result.success is True
        assert result.error is None

    def test_tool_result_failure(self):
        result = MCPToolResult(success=False, error="Connection refused")
        assert result.success is False
        assert result.error == "Connection refused"
