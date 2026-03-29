import asyncio
import httpx
import sys
import os

# Add backend to path so we can import core and config
sys.path.append(os.path.join(os.getcwd(), "backend"))

from core.action_dispatcher import ActionDispatcher

async def verify():
    dispatcher = ActionDispatcher()
    
    # Test case 1: Chat (should work without any MCP server)
    print("Testing 'chat' intent...")
    chat_intent = {
        "intent": "chat",
        "action": "reply",
        "parameters": {},
        "response": "Hello, I am NOVA."
    }
    result = await dispatcher.dispatch(chat_intent)
    print(f"Chat result: {result}\n")
    
    # Test case 2: Browser (requires browser_mcp.py on 8001)
    print("Testing 'browser' intent (expects failure if server is down)...")
    browser_intent = {
        "intent": "browser",
        "action": "open_url",
        "parameters": {"url": "https://google.com"}
    }
    result = await dispatcher.dispatch(browser_intent)
    print(f"Browser result: {result}\n")

if __name__ == "__main__":
    asyncio.run(verify())
