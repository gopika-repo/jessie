"""
NOVA — ContextManager Tests
Tests conversation context building, history updates, session data, and clearing.
"""

import os
import sys
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from core.context_manager import ContextManager


class TestContextManagerInit:
    def test_default_max_history(self):
        cm = ContextManager()
        assert cm.history.maxlen == 20

    def test_custom_max_history(self):
        cm = ContextManager(max_history=5)
        assert cm.history.maxlen == 5

    def test_empty_initial_state(self):
        cm = ContextManager()
        assert len(cm.history) == 0
        assert cm.session_data == {}


class TestContextManagerBuild:
    def test_build_returns_history_and_session(self):
        cm = ContextManager()
        ctx = cm.build("hello")
        assert "history" in ctx
        assert "session" in ctx
        assert ctx["history"] == []
        assert ctx["session"] == {}

    def test_build_includes_history(self):
        cm = ContextManager()
        cm.update("hi", {"response": "hello", "action": "chat"})
        ctx = cm.build("next message")
        assert len(ctx["history"]) == 1
        assert ctx["history"][0]["user"] == "hi"

    def test_build_merges_extra_context(self):
        cm = ContextManager()
        extra = {"mood": "happy", "location": "office"}
        ctx = cm.build("test", extra_context=extra)
        assert ctx["mood"] == "happy"
        assert ctx["location"] == "office"

    def test_build_without_extra_context(self):
        cm = ContextManager()
        ctx = cm.build("test", extra_context=None)
        assert "history" in ctx
        assert "session" in ctx


class TestContextManagerUpdate:
    def test_update_appends_to_history(self):
        cm = ContextManager()
        cm.update("open browser", {"response": "Opening...", "action": "browser.open"})
        assert len(cm.history) == 1
        entry = cm.history[0]
        assert entry["user"] == "open browser"
        assert entry["response"] == "Opening..."
        assert entry["action"] == "browser.open"

    def test_update_multiple_entries(self):
        cm = ContextManager()
        for i in range(5):
            cm.update(f"msg {i}", {"response": f"resp {i}", "action": f"act {i}"})
        assert len(cm.history) == 5

    def test_update_respects_max_history(self):
        cm = ContextManager(max_history=3)
        for i in range(10):
            cm.update(f"msg {i}", {"response": f"resp {i}", "action": ""})
        assert len(cm.history) == 3
        # Oldest entry should be msg 7 (the 8th, since 0-indexed)
        assert cm.history[0]["user"] == "msg 7"

    def test_update_handles_missing_response_key(self):
        cm = ContextManager()
        cm.update("test", {})
        assert cm.history[0]["response"] == ""
        assert cm.history[0]["action"] == ""


class TestContextManagerSessionData:
    def test_set_session_data(self):
        cm = ContextManager()
        cm.set_session_data("user_name", "Gomathi")
        assert cm.session_data["user_name"] == "Gomathi"

    def test_set_session_data_overwrites(self):
        cm = ContextManager()
        cm.set_session_data("theme", "light")
        cm.set_session_data("theme", "dark")
        assert cm.session_data["theme"] == "dark"

    def test_session_data_in_build(self):
        cm = ContextManager()
        cm.set_session_data("lang", "en")
        ctx = cm.build("test")
        assert ctx["session"]["lang"] == "en"


class TestContextManagerClear:
    def test_clear_resets_history(self):
        cm = ContextManager()
        cm.update("msg", {"response": "resp", "action": ""})
        cm.clear()
        assert len(cm.history) == 0

    def test_clear_resets_session_data(self):
        cm = ContextManager()
        cm.set_session_data("key", "value")
        cm.clear()
        assert cm.session_data == {}

    def test_clear_on_empty_is_safe(self):
        cm = ContextManager()
        cm.clear()
        assert len(cm.history) == 0
        assert cm.session_data == {}
