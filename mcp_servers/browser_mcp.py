import asyncio
import base64
import logging
from typing import Any, Dict, List, Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from playwright.async_api import async_playwright, Browser, Page, Playwright

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("BrowserMCP")

app = FastAPI(title="Browser MCP Server", description="MCP server for browser automation via Playwright", version="1.0.0")

# Global variables to hold the browser and page
playwright_instance: Optional[Playwright] = None
browser_instance: Optional[Browser] = None
page_instance: Optional[Page] = None

@app.on_event("startup")
async def startup_event():
    global playwright_instance, browser_instance, page_instance
    try:
        playwright_instance = await async_playwright().start()
        # Launch headed so we can see what's happening, or headless if preferred.
        browser_instance = await playwright_instance.chromium.launch(headless=False)
        context = await browser_instance.new_context()
        page_instance = await context.new_page()
        logger.info("Playwright browser initialized.")
    except Exception as e:
        logger.error(f"Failed to initialize Playwright: {e}")

@app.on_event("shutdown")
async def shutdown_event():
    global playwright_instance, browser_instance
    if browser_instance:
        await browser_instance.close()
    if playwright_instance:
        await playwright_instance.stop()
    logger.info("Playwright browser stopped.")

class ToolRequest(BaseModel):
    tool_name: str
    parameters: Dict[str, Any]

# Defined Tools
TOOLS = [
    {
        "name": "open_url",
        "description": "Open a URL in the browser",
        "parameters": {
            "type": "object",
            "properties": {"url": {"type": "string"}},
            "required": ["url"]
        }
    },
    {
        "name": "google_search",
        "description": "Open Google and search for a query",
        "parameters": {
            "type": "object",
            "properties": {"query": {"type": "string"}},
            "required": ["query"]
        }
    },
    {
        "name": "click_element",
        "description": "Click an element on the current page given a CSS selector",
        "parameters": {
            "type": "object",
            "properties": {"selector": {"type": "string"}},
            "required": ["selector"]
        }
    },
    {
        "name": "type_text",
        "description": "Type text into the currently focused element or selector",
        "parameters": {
            "type": "object",
            "properties": {
                "text": {"type": "string"},
                "selector": {"type": "string", "description": "Optional CSS selector to target"}
            },
            "required": ["text"]
        }
    },
    {
        "name": "get_page_content",
        "description": "Return the visible text or HTML content of the current page",
        "parameters": {
            "type": "object",
            "properties": {}
        }
    },
    {
        "name": "scroll",
        "description": "Scroll the page up or down",
        "parameters": {
            "type": "object",
            "properties": {
                "direction": {"type": "string", "enum": ["up", "down"]},
                "amount": {"type": "integer"}
            },
            "required": ["direction", "amount"]
        }
    },
    {
        "name": "take_screenshot",
        "description": "Take a screenshot of the current page and return as base64 string",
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
        raise HTTPException(status_code=500, detail="Browser page is not initialized")
    
    tool = req.tool_name
    params = req.parameters
    logger.info(f"Executing tool {tool} with params {params}")
    
    try:
        if tool == "open_url":
            url = params.get("url")
            await page_instance.goto(url, wait_until="networkidle")
            return {"status": "success", "url": page_instance.url}
            
        elif tool == "google_search":
            query = params.get("query")
            await page_instance.goto(f"https://www.google.com/search?q={query}")
            return {"status": "success", "query": query}
            
        elif tool == "click_element":
            selector = params.get("selector")
            await page_instance.wait_for_selector(selector)
            await page_instance.click(selector)
            return {"status": "success", "selector": selector}
            
        elif tool == "type_text":
            text = params.get("text")
            selector = params.get("selector")
            if selector:
                await page_instance.wait_for_selector(selector)
                await page_instance.fill(selector, text)
            else:
                await page_instance.keyboard.type(text)
            return {"status": "success", "text_typed": text}
            
        elif tool == "get_page_content":
            # Extract plain text from body
            content = await page_instance.evaluate("document.body.innerText")
            return {"status": "success", "content": content}
            
        elif tool == "scroll":
            direction = params.get("direction")
            amount = params.get("amount")
            sign = 1 if direction == "down" else -1
            await page_instance.evaluate(f"window.scrollBy(0, {sign * amount})")
            return {"status": "success", "scrolled": f"{direction} {amount}px"}
            
        elif tool == "take_screenshot":
            screenshot_bytes = await page_instance.screenshot()
            base64_img = base64.b64encode(screenshot_bytes).decode('utf-8')
            return {"status": "success", "screenshot_base64": base64_img}
            
        else:
            raise HTTPException(status_code=400, detail=f"Unknown tool: {tool}")
            
    except Exception as e:
        logger.error(f"Error executing {tool}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
