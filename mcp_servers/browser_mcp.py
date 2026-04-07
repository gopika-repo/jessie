import asyncio
import base64
import logging
import subprocess
from typing import Any, Dict, List, Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("BrowserMCP")

app = FastAPI(
    title="Browser MCP Server",
    description="MCP server for browser automation",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------- Optional Playwright support ----------
playwright_instance = None
browser_instance = None
page_instance = None
USE_PLAYWRIGHT = False

@app.on_event("startup")
async def startup_event():
    global playwright_instance, browser_instance, page_instance, USE_PLAYWRIGHT
    try:
        from playwright.async_api import async_playwright
        playwright_instance = await async_playwright().start()
        browser_instance = await playwright_instance.chromium.launch(headless=False)
        context = await browser_instance.new_context()
        page_instance = await context.new_page()
        USE_PLAYWRIGHT = True
        logger.info("✅ Playwright browser initialized (full mode)")
    except Exception as e:
        logger.warning(f"⚠️  Playwright not available ({e}), using subprocess fallback")
        USE_PLAYWRIGHT = False

@app.on_event("shutdown")
async def shutdown_event():
    global playwright_instance, browser_instance
    if browser_instance:
        await browser_instance.close()
    if playwright_instance:
        await playwright_instance.stop()
    logger.info("Browser MCP stopped.")


class ToolRequest(BaseModel):
    tool_name: str
    parameters: Dict[str, Any] = {}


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
                "selector": {"type": "string", "description": "Optional CSS selector"}
            },
            "required": ["text"]
        }
    },
    {
        "name": "get_page_content",
        "description": "Return the visible text content of the current page",
        "parameters": {"type": "object", "properties": {}}
    },
    {
        "name": "take_screenshot",
        "description": "Take a screenshot of the current page",
        "parameters": {"type": "object", "properties": {}}
    }
]


@app.get("/health")
async def health():
    return {
        "status": "ok",
        "mode": "playwright" if USE_PLAYWRIGHT else "subprocess",
        "service": "browser_mcp"
    }


@app.get("/tools")
async def get_tools():
    return {"tools": TOOLS}


@app.post("/execute")
async def execute_tool(req: ToolRequest):
    global page_instance
    tool = req.tool_name
    params = req.parameters
    logger.info(f"Executing tool '{tool}' with params {params}")

    try:
        # ── open_url ──────────────────────────────────────────
        if tool == "open_url":
            url = params.get("url", "https://google.com")
            if USE_PLAYWRIGHT and page_instance:
                await page_instance.goto(url, wait_until="domcontentloaded")
                return {"result": f"Opened {url} in Playwright browser", "status": "success"}
            else:
                subprocess.Popen(["start", url], shell=True)
                return {"result": f"Opened {url} in default browser", "status": "success"}

        # ── google_search ─────────────────────────────────────
        elif tool == "google_search":
            query = params.get("query", "")
            url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
            if USE_PLAYWRIGHT and page_instance:
                await page_instance.goto(url, wait_until="domcontentloaded")
                return {"result": f"Searched Google for: {query}", "status": "success"}
            else:
                subprocess.Popen(["start", url], shell=True)
                return {"result": f"Searched Google for: {query}", "status": "success"}

        # ── click_element ─────────────────────────────────────
        elif tool == "click_element":
            selector = params.get("selector", "")
            if USE_PLAYWRIGHT and page_instance:
                await page_instance.wait_for_selector(selector, timeout=5000)
                await page_instance.click(selector)
                return {"result": f"Clicked element: {selector}", "status": "success"}
            else:
                return {"result": "click_element requires Playwright mode", "status": "fallback"}

        # ── type_text ─────────────────────────────────────────
        elif tool == "type_text":
            text = params.get("text", "")
            selector = params.get("selector")
            if USE_PLAYWRIGHT and page_instance:
                if selector:
                    await page_instance.wait_for_selector(selector, timeout=5000)
                    await page_instance.fill(selector, text)
                else:
                    await page_instance.keyboard.type(text)
                return {"result": f"Typed: {text}", "status": "success"}
            else:
                return {"result": "type_text requires Playwright mode", "status": "fallback"}

        # ── get_page_content ──────────────────────────────────
        elif tool == "get_page_content":
            if USE_PLAYWRIGHT and page_instance:
                content = await page_instance.evaluate("document.body.innerText")
                return {"result": content[:2000], "status": "success"}
            else:
                return {"result": "get_page_content requires Playwright mode", "status": "fallback"}

        # ── take_screenshot ───────────────────────────────────
        elif tool == "take_screenshot":
            if USE_PLAYWRIGHT and page_instance:
                screenshot_bytes = await page_instance.screenshot()
                b64 = base64.b64encode(screenshot_bytes).decode("utf-8")
                return {"result": "Screenshot captured", "screenshot_base64": b64, "status": "success"}
            else:
                try:
                    import pyautogui
                    screenshot = pyautogui.screenshot()
                    screenshot.save("screenshot.png")
                    return {"result": "Screenshot saved to screenshot.png", "status": "success"}
                except Exception:
                    return {"result": "Screenshot not available without Playwright or pyautogui", "status": "fallback"}

        else:
            raise HTTPException(status_code=400, detail=f"Unknown tool: {tool}")

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error executing {tool}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)
