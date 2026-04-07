"""
NOVA AI — MCP Server Launcher
Starts all 6 MCP micro-services on ports 8001-8006.
Run from the project root:  python start_servers.py
"""
import subprocess
import sys
import time
import os
import signal

# Ensure we run from the project root (where mcp_servers/ lives)
os.chdir(os.path.dirname(os.path.abspath(__file__)))

servers = [
    ("Browser MCP",   "mcp_servers.browser_mcp:app",   8001),
    ("WhatsApp MCP",  "mcp_servers.whatsapp_mcp:app",   8002),
    ("Notes MCP",     "mcp_servers.notes_mcp:app",      8003),
    ("Files MCP",     "mcp_servers.files_mcp:app",      8004),
    ("System MCP",    "mcp_servers.system_mcp:app",     8005),
    ("Memory MCP",    "mcp_servers.memory_mcp:app",     8006),
]

processes = []
failed = []

print("=" * 50)
print("  NOVA AI — MCP Server Launcher")
print("=" * 50)
print()

for name, module, port in servers:
    print(f"  🚀 Starting {name} on port {port}...", end=" ", flush=True)
    try:
        p = subprocess.Popen(
            [sys.executable, "-m", "uvicorn", module,
             "--host", "0.0.0.0", "--port", str(port),
             "--log-level", "warning"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        # Give it a moment to fail fast if module is broken
        time.sleep(1.5)
        if p.poll() is not None:
            # Process already exited — something went wrong
            stderr = p.stderr.read().decode() if p.stderr else ""
            print(f"❌ FAILED")
            failed.append((name, port, stderr.strip().split("\n")[-1] if stderr else "unknown error"))
        else:
            processes.append((name, port, p))
            print(f"✅ OK")
    except Exception as e:
        print(f"❌ ERROR: {e}")
        failed.append((name, port, str(e)))

print()
print("-" * 50)
if processes:
    print(f"  ✅ {len(processes)} server(s) running:")
    for name, port, _ in processes:
        print(f"     • {name:15s} → http://localhost:{port}")

if failed:
    print(f"\n  ⚠️  {len(failed)} server(s) failed:")
    for name, port, err in failed:
        print(f"     • {name:15s} (port {port}): {err}")

print("-" * 50)
print("\n  Press Ctrl+C to stop all servers\n")

try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    print("\n  Shutting down all servers...")
    for name, port, p in processes:
        p.terminate()
        print(f"  ⏹  {name} stopped")
    print("\n  All servers stopped. Goodbye! 👋")
