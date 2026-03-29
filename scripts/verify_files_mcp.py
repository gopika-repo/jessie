import asyncio
import sys
import os

# Add mcp-servers to path
sys.path.append(os.path.join(os.getcwd(), "mcp-servers"))

from files.server import FilesServer

async def test_files_server():
    server = FilesServer(name="test-files", port=9004)
    await server.setup()
    
    print(f"Registered tools: {list(server.tools_metadata.keys())}")
    
    # Test read_file (read this script)
    result = await server.tools_metadata["read_file"]["handler"](path=__file__)
    print(f"Read file result: {result.get('status') or 'success'}")
    
    # Test list_directory
    result = await server.tools_metadata["list_directory"]["handler"](path=".")
    print(f"List directory result: {len(result.get('entries', []))} items found")
    
    # Test write_file and move_file
    test_file = "test_temp.txt"
    move_dest = "test_temp_moved.txt"
    
    await server.tools_metadata["write_file"]["handler"](path=test_file, content="Hello MCP")
    print(f"Wrote {test_file}")
    
    await server.tools_metadata["move_file"]["handler"](source=test_file, destination=move_dest)
    print(f"Moved to {move_dest}")
    
    if os.path.exists(move_dest):
        print("Verification SUCCESS: move_file works!")
        os.remove(move_dest)
    else:
        print("Verification FAILED: move_file did not move the file")

if __name__ == "__main__":
    asyncio.run(test_files_server())
