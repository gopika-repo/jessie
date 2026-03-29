"""
NOVA — Pydantic Schemas
Shared data models used across the backend.
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


# ── Enums ────────────────────────────────────────────────────
class CommandSource(str, Enum):
    TEXT = "text"
    VOICE = "voice"


class IntentCategory(str, Enum):
    BROWSER = "browser"
    WHATSAPP = "whatsapp"
    NOTES = "notes"
    FILES = "files"
    SYSTEM = "system"
    CALENDAR = "calendar"
    CHAT = "chat"


class MemoryCategory(str, Enum):
    CONTACT = "contact"
    PREFERENCE = "preference"
    HABIT = "habit"
    INTERACTION = "interaction"
    GENERAL = "general"


# ── Command Models ───────────────────────────────────────────
class CommandInput(BaseModel):
    text: str
    source: CommandSource = CommandSource.TEXT
    context: Optional[dict] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class Intent(BaseModel):
    category: IntentCategory
    action: str
    parameters: dict = Field(default_factory=dict)
    confidence: float = 0.0
    response: Optional[str] = None


class ActionResult(BaseModel):
    status: str = "success"
    action: Optional[str] = None
    response: str = ""
    metadata: Optional[dict] = None
    duration_ms: Optional[int] = None


# ── Memory Models ────────────────────────────────────────────
class MemoryRecord(BaseModel):
    id: str
    content: str
    category: MemoryCategory = MemoryCategory.GENERAL
    metadata: Optional[dict] = None
    created_at: Optional[datetime] = None
    score: Optional[float] = None


# ── MCP Models ───────────────────────────────────────────────
class MCPToolCall(BaseModel):
    server: str
    tool_name: str
    arguments: dict = Field(default_factory=dict)


class MCPToolResult(BaseModel):
    success: bool
    result: Optional[dict] = None
    error: Optional[str] = None
