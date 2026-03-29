import asyncio
import logging
import os
from typing import Any, Dict, List, Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from playwright.async_api import async_playwright, BrowserContext, Page, Playwright

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("WhatsAppMCP")

app = FastAPI(title="WhatsApp MCP Server", description="MCP server for WhatsApp Web automation", version="1.0.0")

# Global instances
playwright_instance: Optional[Playwright] = None
context_instance: Optional[BrowserContext] = None
page_instance: Optional[Page] = None

@app.on_event("startup")
async def startup_event():
    global playwright_instance, context_instance, page_instance
    try:
        playwright_instance = await async_playwright().start()
        user_data_dir = os.path.join(os.getcwd(), "whatsapp_data")
        
        context_instance = await playwright_instance.chromium.launch_persistent_context(
            user_data_dir=user_data_dir,
            headless=False, # Keep visible for QR code scanning
            args=['--no-sandbox', '--disable-setuid-sandbox']
        )
        
        pages = context_instance.pages
        page_instance = pages[0] if pages else await context_instance.new_page()
        await page_instance.goto("https://web.whatsapp.com/")
        logger.info("WhatsApp Web initialized. Please scan QR code if first run.")
    except Exception as e:
        logger.error(f"Failed to initialize Playwright: {e}")

@app.on_event("shutdown")
async def shutdown_event():
    global context_instance, playwright_instance
    try:
        if context_instance:
            await context_instance.close()
        if playwright_instance:
            await playwright_instance.stop()
        logger.info("Playwright stopped.")
    except Exception as e:
        logger.error(f"Error during shutdown: {e}")

class ToolRequest(BaseModel):
    tool_name: str
    parameters: Dict[str, Any]

TOOLS = [
    {
        "name": "send_message",
        "description": "Find a contact, open chat and send a message",
        "parameters": {
            "type": "object",
            "properties": {
                "contact_name": {"type": "string"},
                "message": {"type": "string"}
            },
            "required": ["contact_name", "message"]
        }
    },
    {
        "name": "read_messages",
        "description": "Return recent messages from a specific contact",
        "parameters": {
            "type": "object",
            "properties": {
                "contact_name": {"type": "string"},
                "count": {"type": "integer", "default": 5}
            },
            "required": ["contact_name"]
        }
    },
    {
        "name": "get_contacts",
        "description": "Return a predefined list of known contacts (or scrape recent contacts)",
        "parameters": {
            "type": "object",
            "properties": {}
        }
    }
]

@app.get("/tools")
async def get_tools():
    return {"tools": TOOLS}

@app.post("/execute")
async def execute_tool(req: ToolRequest):
    global page_instance
    if not page_instance:
        raise HTTPException(status_code=500, detail="Page instance is not initialized")
    
    tool = req.tool_name
    params = req.parameters
    logger.info(f"Executing tool {tool} with params {params}")
    
    try:
        # Check if chat list is loaded
        search_box_selector = 'div[contenteditable="true"][data-tab="3"]'
        
        async def wait_and_search(name: str):
            await page_instance.wait_for_selector(search_box_selector, timeout=30000)
            await page_instance.click(search_box_selector)
            # Clear input
            await page_instance.keyboard.press('Control+A')
            await page_instance.keyboard.press('Backspace')
            await page_instance.type(search_box_selector, name)
            await asyncio.sleep(2)
            # Click the first result that matches the name in the chat list
            chat_selector = f'span[title="{name}"]'
            await page_instance.wait_for_selector(chat_selector, timeout=10000)
            await page_instance.click(chat_selector)
            await asyncio.sleep(1)

        if tool == "send_message":
            contact_name = params.get("contact_name")
            message = params.get("message")
            await wait_and_search(contact_name)
            
            # Message input box
            msg_box_selector = 'div[contenteditable="true"][data-tab="10"]'
            await page_instance.wait_for_selector(msg_box_selector)
            await page_instance.type(msg_box_selector, message)
            await page_instance.keyboard.press('Enter')
            return {"status": "success", "message_sent": message, "to": contact_name}
            
        elif tool == "read_messages":
            contact_name = params.get("contact_name")
            count = params.get("count", 5)
            await wait_and_search(contact_name)
            
            # Scrape messages
            msg_selector = 'div.message-in, div.message-out'
            await page_instance.wait_for_selector(msg_selector)
            messages = await page_instance.query_selector_all(msg_selector)
            
            texts = []
            for m in messages[-count:]:
                text = await m.inner_text()
                texts.append(text.replace('\n', ' '))
                
            return {"status": "success", "messages": texts}
            
        elif tool == "get_contacts":
            # Just grab the titles of the recent chats in the sidebar
            chat_titles_selector = 'span[title]'
            await page_instance.wait_for_selector(chat_titles_selector)
            titles = await page_instance.query_selector_all('div[aria-label="Chat list"] span[title]')
            contacts = set()
            for t in titles:
                title = await t.get_attribute('title')
                if title: contacts.add(title)
            return {"status": "success", "contacts": list(contacts)}
            
        else:
            raise HTTPException(status_code=400, detail=f"Unknown tool: {tool}")
            
    except Exception as e:
        logger.error(f"Error executing {tool}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8002)
