import httpx
import json
import logging
from typing import Any, AsyncGenerator, Dict, List, Optional

logger = logging.getLogger("NOVA.LLMClient")

NOVA_SYSTEM_PROMPT = """You are NOVA, an intelligent AI assistant with full control over the user's computer.
You are precise, fast, and proactive. When given a task, break it into steps, execute each step using your tools, and confirm completion. 
Speak like Jarvis — confident, concise, slightly witty.

When you need to use a tool to accomplish a task, return a JSON block formatted exactly like this:
```json
{
  "tool": "tool_name",
  "parameters": {
    "param1": "value1"
  }
}
```
Only use one tool at a time. After you receive the tool result, you can use another tool or provide your final spoken response.
If you DO NOT need to use a tool, simply reply with your final conversational response. Do not format your final conversational response as JSON.
"""

class LLMClient:
    def __init__(self, model: str = "llama3.3", base_url: str = "http://localhost:11434"):
        self.model = model
        self.base_url = base_url
        self.client = httpx.AsyncClient(timeout=120.0)

    async def chat_stream(self, messages: List[Dict[str, str]], tools: List[Dict] = None) -> AsyncGenerator[Dict, None]:
        """
        Sends a chat request to Ollama with streaming enabled.
        This parses the raw text looking for standard tool calls or conversational text.
        """
        url = f"{self.base_url}/api/chat"
        
        # Inject system prompt if not present
        if not any(m.get("role") == "system" for m in messages):
            messages.insert(0, {"role": "system", "content": NOVA_SYSTEM_PROMPT})
            
        # We append tool definitions to the system prompt so the LLM knows what tools are available
        if tools:
            tools_json = json.dumps(tools, indent=2)
            messages[0]["content"] += f"\n\nAvailable Tools:\n{tools_json}"

        payload = {
            "model": self.model,
            "messages": messages,
            "stream": True
        }

        full_response_text = ""
        is_tool_call = False
        
        try:
            async with self.client.stream("POST", url, json=payload) as response:
                if response.status_code != 200:
                    yield {"type": "error", "content": f"Ollama API returned {response.status_code}"}
                    return
                
                async for line in response.aiter_lines():
                    if not line:
                        continue
                    try:
                        data = json.loads(line)
                        chunk = data.get("message", {}).get("content", "")
                        if chunk:
                            full_response_text += chunk
                            
                            # Simple heuristic: if it starts looking like a JSON block, don't stream it as spoken text yet
                            if "```json" in full_response_text or full_response_text.strip().startswith("{"):
                                is_tool_call = True
                                yield {"type": "thinking", "content": "Formulating tool code..."}
                            elif not is_tool_call:
                                yield {"type": "content_chunk", "content": chunk}
                    except json.JSONDecodeError:
                        continue
                        
            # After streaming is complete, parse if it was a tool call
            if is_tool_call:
                # Try to extract json block
                try:
                    start_idx = full_response_text.find("```json")
                    if start_idx != -1:
                        end_idx = full_response_text.find("```", start_idx + 7)
                        json_str = full_response_text[start_idx + 7:end_idx].strip()
                    else:
                        json_str = full_response_text.strip()
                        if json_str.startswith("```"):
                            json_str = json_str[3:].strip()
                            if json_str.endswith("```"):
                                json_str = json_str[:-3].strip()

                    parsed_tool = json.loads(json_str)
                    if "tool" in parsed_tool:
                        yield {
                            "type": "parsed_tool_call", 
                            "tool": parsed_tool["tool"], 
                            "parameters": parsed_tool.get("parameters", {})
                        }
                        return
                except Exception as e:
                    logger.error(f"Failed to parse tool JSON: {e} - Raw text: {full_response_text}")
                    yield {"type": "error", "content": "I encountered an error trying to execute a tool."}
                    return
            
            # If not a tool call and we didn't yield chunks properly, yield the full response
            if full_response_text and not is_tool_call:
                yield {"type": "full_response", "content": full_response_text}

        except Exception as e:
            logger.error(f"Ollama streaming failed: {e}")
            yield {"type": "error", "content": f"Connection to LLM failed: {e}"}

    async def generate_fast(self, prompt: str) -> str:
        """Non-streaming fast generation for quick intent parsing or summarization."""
        url = f"{self.base_url}/api/generate"
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False
        }
        try:
            response = await self.client.post(url, json=payload)
            response.raise_for_status()
            return response.json().get("response", "").strip()
        except Exception as e:
            logger.error(f"Fast generation failed: {e}")
            return ""

    async def close(self):
        await self.client.aclose()
