import httpx
import json
import subprocess

OLLAMA_URL = "http://localhost:11434/api/generate"
OLLAMA_MODEL = "llama3.2"

SYSTEM_PROMPT = """You are NOVA, a Jarvis-like AI assistant.
You control the user's computer. Be helpful, concise, and smart.

You can use these tools by responding in JSON:
- browser: open websites, google search
- system: open apps, get CPU/RAM stats
- notes: create and search notes
- files: manage files
- whatsapp: send messages
- memory: remember things

ALWAYS respond in this exact JSON format:
{
  "thought": "brief reasoning",
  "action": "browser|system|notes|files|whatsapp|memory|none",
  "action_input": {"tool": "tool_name", "params": {}},
  "response": "what to say to user"
}

For casual chat, use action: "none".
Examples:
- "open google" → action: "browser", tool: "open_url", params: {"url": "https://google.com"}
- "search for cats" → action: "browser", tool: "google_search", params: {"query": "cats"}
- "cpu usage" → action: "system", tool: "get_system_stats", params: {}
- "hi" → action: "none", response: "Hello! How can I help you today?"
"""

MCP_PORTS = {
    "browser": 8001,
    "whatsapp": 8002,
    "notes": 8003,
    "files": 8004,
    "system": 8005,
    "memory": 8006
}

async def process_message(text: str, websocket) -> str:
    """Main entry point. Takes user text, returns NOVA response."""
    try:
        # Call Ollama
        full_prompt = SYSTEM_PROMPT + f"\n\nUser: {text}\nNOVA:"
        
        async with httpx.AsyncClient(timeout=120.0) as client:
            resp = await client.post(OLLAMA_URL, json={
                "model": OLLAMA_MODEL,
                "prompt": full_prompt,
                "stream": False
            })
            
            if resp.status_code != 200:
                return f"Ollama error: {resp.status_code}. Is Ollama running?"
            
            raw = resp.json().get("response", "")
        
        # Parse LLM output
        parsed = parse_llm_output(raw)
        
        # Send thought to UI
        if parsed.get("thought"):
            await websocket.send_json({
                "type": "thinking",
                "thought": parsed["thought"]
            })
        
        # Execute tool if needed
        action = parsed.get("action", "none")
        if action and action != "none" and action in MCP_PORTS:
            tool_info = parsed.get("action_input", {})
            tool_name = tool_info.get("tool", "")
            tool_params = tool_info.get("params", {})
            
            # Tell UI we're calling a tool
            await websocket.send_json({
                "type": "tool_call",
                "tool": f"{action}.{tool_name}",
                "params": tool_params
            })
            
            # Call the MCP server
            result = await call_mcp(action, tool_name, tool_params)
            
            # Tell UI we got result
            await websocket.send_json({
                "type": "tool_result",
                "result": str(result)[:200]
            })
        
        # Return final response
        return parsed.get("response", raw)
        
    except httpx.ConnectError:
        return "Cannot reach Ollama. Please run: ollama serve"
    except httpx.ReadTimeout:
        return "Ollama took too long to think. (Timeout)"
    except Exception as e:
        return f"Error ({type(e).__name__}): {str(e)}"


def parse_llm_output(raw: str) -> dict:
    """Safely parse LLM JSON output, never crash."""
    raw = raw.strip()
    
    # Try direct JSON parse
    try:
        return json.loads(raw)
    except:
        pass
    
    # Try extracting JSON from markdown code blocks
    if "```json" in raw:
        try:
            start = raw.index("```json") + 7
            end = raw.index("```", start)
            return json.loads(raw[start:end].strip())
        except:
            pass
    
    if "```" in raw:
        try:
            start = raw.index("```") + 3
            end = raw.index("```", start)
            return json.loads(raw[start:end].strip())
        except:
            pass
    
    # Try finding { } block
    try:
        start = raw.index("{")
        end = raw.rindex("}") + 1
        return json.loads(raw[start:end])
    except:
        pass
    
    # Fallback: treat as plain text response
    return {
        "thought": "Processing...",
        "action": "none",
        "action_input": {},
        "response": raw
    }


async def call_mcp(service: str, tool: str, params: dict) -> str:
    """Call an MCP server tool."""
    port = MCP_PORTS.get(service)
    if not port:
        return f"Unknown service: {service}"
    
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.post(
                f"http://localhost:{port}/execute",
                json={"tool_name": tool, "parameters": params}
            )
            if resp.status_code == 200:
                # Handle our new fallback mode response structure from browser MCP or the old structure from other MCPs
                data = resp.json()
                return data.get("result", data.get("status", "Done"))
            else:
                return f"MCP error {resp.status_code}"
    except httpx.ConnectError:
        # ** FALLBACK LOGIC ** 
        if service == "browser":
            if tool == "open_url":
                url = params.get("url", "https://google.com")
                subprocess.Popen(["start", url], shell=True)
                return f"Fallback: Opened {url} in local browser (MCP port {port} offline)"
            elif tool == "google_search":
                query = params.get("query", "")
                url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
                subprocess.Popen(["start", url], shell=True)
                return f"Fallback: Searched Google for '{query}' (MCP port {port} offline)"
        
        return f"{service} MCP server not running on port {port}"
    except Exception as e:
        return f"MCP call failed: {str(e)}"
