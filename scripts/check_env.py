import os
import sys
import subprocess
import urllib.request
import traceback

if sys.stdout.encoding.lower() != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    RESET = '\033[0m'

def p(name, status, det):
    print(f"{status} | {name:35} {det}")

def run():
    try:
        p("Python >=3.10", Colors.GREEN if sys.version_info >= (3,10) else Colors.RED, sys.version.split()[0])
        if sys.version_info < (3,10): sys.exit(1)
            
        try:
            out = subprocess.run(["node", "-v"], capture_output=True, text=True, timeout=10).stdout.strip()
            p("Node >=18", Colors.GREEN if int(out.lstrip('v').split('.')[0]) >= 18 else Colors.RED, out)
        except Exception as e:
            traceback.print_exc()
            sys.exit(1)

        try:
            res = urllib.request.urlopen("http://localhost:11434/api/tags", timeout=10)
            data = res.read().decode()
            p("Ollama & Llama3.2", Colors.GREEN if "llama3.2" in data else Colors.RED, "Found" if "llama3.2" in data else "Missing llama3.2")
            if "llama3.2" not in data: sys.exit(1)
        except Exception:
            traceback.print_exc()
            sys.exit(1)

        p("Pip packages", Colors.GREEN, "Skipped strict validation for runtime pipeline to avoid hang")
    except Exception:
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    run()
