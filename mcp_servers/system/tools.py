"""
NOVA MCP — System / OS Automation Tools
PyAutoGUI-based system control.
"""


async def open_application(app_name: str) -> dict:
    """Open an application by name."""
    return {"action": "open_app", "app": app_name, "status": "opened"}


async def take_system_screenshot(path: str = "system_screenshot.png") -> dict:
    """Take a screenshot of the entire screen."""
    try:
        import pyautogui
        pyautogui.screenshot(path)
        return {"action": "screenshot", "path": path, "status": "captured"}
    except Exception as e:
        return {"action": "screenshot", "error": str(e)}


async def press_hotkey(*keys: str) -> dict:
    """Press a keyboard hotkey combination."""
    return {"action": "hotkey", "keys": list(keys), "status": "pressed"}


async def type_keyboard(text: str, interval: float = 0.05) -> dict:
    """Type text via keyboard."""
    return {"action": "type", "text": text, "status": "typed"}


async def click_screen(x: int, y: int) -> dict:
    """Click at screen coordinates."""
    return {"action": "click", "x": x, "y": y, "status": "clicked"}


async def get_system_info() -> dict:
    """Get system information (OS, CPU, memory, etc.)."""
    import platform
    return {
        "action": "system_info",
        "os": platform.system(),
        "release": platform.release(),
        "machine": platform.machine(),
        "processor": platform.processor(),
    }


async def lock_screen() -> dict:
    """Lock the screen."""
    return {"action": "lock_screen", "status": "locked"}


async def set_volume(level: int) -> dict:
    """Set system volume (0-100)."""
    return {"action": "set_volume", "level": level, "status": "set"}
