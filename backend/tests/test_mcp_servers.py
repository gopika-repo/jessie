import pytest
import urllib.request
import json
import time
import os
import sys
import traceback

if sys.stdout.encoding.lower() != 'utf-8': sys.stdout.reconfigure(encoding='utf-8')

def req(name, url, payload=None):
    try:
        rq = urllib.request.Request(url, data=json.dumps(payload).encode() if payload else None, headers={"Content-Type": "application/json"})
        start = time.time()
        with urllib.request.urlopen(rq, timeout=10.0) as r: # Rule 2: 10s strict timeout
            txt = r.read().decode()
            dur = time.time() - start
            assert "error" not in txt.lower() and "exception" not in txt.lower(), f"Failed with {txt}"
            return txt
    except urllib.error.HTTPError as e:
        status = e.code
        traceback.print_exc() 
        pytest.fail(f"HTTP {status} 500s detected on {name}")
    except urllib.error.URLError as e:
        if "10061" in str(e) or "refused" in str(e).lower() or "111" in str(e):
            pytest.skip(f"MCP Server '{name}' offline. Skipping test.")
        pytest.fail(f"URL Error on {name}: {e}")
    except Exception as e:
        traceback.print_exc()
        pytest.fail(f"Tool execution hang < 10s breached / {e}")

@pytest.mark.asyncio
class TestMCPServers:
    async def test_browser_mcp(self):
        req("Browser Tools", "http://localhost:8001/tools")
        req("Browser Search", "http://localhost:8001/execute", {"tool_name":"google_search", "parameters":{"query":"test"}})

    async def test_whatsapp_mcp(self):
        req("WA Tools", "http://localhost:8002/tools")
        
    async def test_notes_mcp(self):
        res = req("Notes Create", "http://localhost:8003/execute", {"tool_name":"create_note", "parameters":{"title":"T","content":"Cont","tags":[]}})
        nid = json.loads(res).get("note_id", "1") if "{" in res else res
        req("Notes Search", "http://localhost:8003/execute", {"tool_name":"search_notes", "parameters":{"query":"Cont"}})
        
    async def test_files_mcp(self):
        # Rule 3: os.path.join mappings
        p = os.path.join("C:\\", "temp", "nova_test.txt")
        req("Files Create", "http://localhost:8004/execute", {"tool_name":"create_file", "parameters":{"path":p, "content":"test"}})

    async def test_system_mcp(self):
        req("Sys Stats", "http://localhost:8005/execute", {"tool_name":"get_system_stats"})

    async def test_memory_mcp(self):
        req("Memory Keep", "http://localhost:8006/execute", {"tool_name":"remember", "parameters":{"key":"k","value":"v","category":"h"}})
