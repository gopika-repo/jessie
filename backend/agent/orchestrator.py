import asyncio
import json
import logging
from typing import AsyncGenerator, Dict, List, Any, Optional

from .llm_client import LLMClient
from .tool_registry import ToolRegistry
from .intent_parser import IntentParser

logger = logging.getLogger("NOVA.Orchestrator")

class AgentOrchestrator:
    def __init__(self):
        self.llm = LLMClient()
        self.tools = ToolRegistry()
        self.parser = IntentParser()
        
        # Short-term memory context: keeps recent turns
        self.conversation_history: List[Dict[str, str]] = []
        self.max_history_turns = 10
        self.max_react_steps = 8  # Prevents infinite tool-calling loops

    async def initialize(self):
        """Must be called at startup to load available MCP tools."""
        await self.tools.load_tools()

    def _add_to_history(self, role: str, content: str):
        self.conversation_history.append({"role": role, "content": content})
        # Keep only the last N messages, excluding huge contexts if needed.
        if len(self.conversation_history) > self.max_history_turns * 2:
            # We pop 2 (one user, one assistant) older messages from index 0
            self.conversation_history = self.conversation_history[-self.max_history_turns * 2:]

    async def _fetch_memory_context(self, query: str) -> str:
        """Helper to quickly check long-term memory via the memory MCP if needed."""
        # Using the tool directly bypassing LLM if intent requires it.
        try:
            recall_result = await self.tools.execute_tool("recall", {"query": query, "limit": 3})
            if recall_result.get("status") == "success" and recall_result.get("results"):
                mem_texts = [m["memory"] for m in recall_result["results"]]
                return "\n".join(mem_texts)
        except Exception as e:
            logger.warning(f"Failed to fetch proactive memory context: {e}")
        return ""

    async def process_user_input(self, text: str) -> AsyncGenerator[Dict[str, Any], None]:
        """
        Main ReAct Loop taking a user request, streaming plan, tool execution,
        and final conversational response to the frontend WebSocket.
        """
        logger.info(f"Received input: {text}")
        yield {"type": "thinking", "thought": "Analyzing request intent..."}

        # 1. Fast Intent Parsing & Proactive Memory Recall
        intent = await self.parser.parse_intent(text, self.llm)
        
        if intent == "memory":
            yield {"type": "thinking", "thought": "Recalling relevant long-term memories..."}
            context = await self._fetch_memory_context(text)
            if context:
                # Provide contextual injection
                text = f"Context from long-term memory: {context}\n\nUser Request: {text}"
                yield {"type": "thinking", "thought": "Memory recalled."}

        # 2. Add request to short-term history
        self._add_to_history("user", text)
        
        # Create a working copy of history for this ReAct loop to avoid mutating global history mid-loop
        active_messages = list(self.conversation_history)
        available_tools = self.tools.get_unified_schema()
        
        steps_taken = 0
        final_response = ""

        # 3. ReAct Pattern Loop
        while steps_taken < self.max_react_steps:
            steps_taken += 1
            has_tool_call = False
            
            # Stream LLM generation
            try:
                async for event in self.llm.chat_stream(active_messages, available_tools):
                    
                    if event["type"] == "content_chunk":
                        # If we get plain text chunks, this might be reasoning or final text
                        yield {"type": "content_chunk", "content": event["content"]}
                        final_response += event["content"]
                        
                    elif event["type"] == "full_response":
                        final_response = event["content"]
                        
                    elif event["type"] == "thinking":
                        # Internal LLM logic formulating a tool call mapping
                        yield {"type": "thinking", "thought": event["content"]}
                        
                    elif event["type"] == "parsed_tool_call":
                        has_tool_call = True
                        tool_name = event["tool"]
                        params = event["parameters"]
                        
                        yield {
                            "type": "tool_call",
                            "tool": tool_name,
                            "params": params
                        }

                        # 4. Act (Execute Tool)
                        result_data = await self.tools.execute_tool(tool_name, params)
                        
                        # Format tool output succinctly so the LLM doesn't choke on huge text
                        result_str = str(result_data)
                        if len(result_str) > 2000:
                            result_str = result_str[:2000] + "... [TRUNCATED]"

                        yield {
                            "type": "tool_result",
                            "result": f"Execution finished for {tool_name}. Status: {result_data.get('status', 'unknown')}"
                        }
                        
                        # 5. Observe (Feed result back into the working context)
                        active_messages.append({
                            "role": "assistant",
                            "content": f"```json\n{json.dumps({'tool': tool_name, 'parameters': params})}\n```"
                        })
                        active_messages.append({
                            "role": "system",
                            "content": f"TOOL RESULT:\n{result_str}\nProvide the next step or your final conversational response."
                        })
                        break # Break out of inner generator loop, trigger next outer loop iteration

            except Exception as e:
                logger.error(f"Error in ReAct loop: {e}")
                yield {"type": "error", "content": f"Processing error: {str(e)}"}
                break

            # If the LLM did not make a new tool call, we consider the response final.
            if not has_tool_call:
                break
                
        # Loop ended (either finalized or hit max bounds)
        if steps_taken >= self.max_react_steps:
            yield {"type": "error", "content": "I hit the maximum underlying step limit while trying to finish the task."}
            self._add_to_history("assistant", "Task aborted due to step limit.")
            return

        # 6. Store final response and stream cleanup
        if final_response:
            self._add_to_history("assistant", final_response)
            yield {"type": "response", "text": final_response}

        logger.info("Task completed.")

    async def shutdown(self):
        """Clean up clients."""
        await self.tools.close()
        await self.llm.close()
