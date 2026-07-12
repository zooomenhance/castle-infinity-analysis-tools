import asyncio
from mcp.client.sse import sse_client
from mcp.client.session import ClientSession

GHIDRA_SSE_URL = "http://127.0.0.1:8080/sse"

async def list_ghidra_tools():
    async with sse_client(GHIDRA_SSE_URL) as (sse_read, sse_write):
        async with ClientSession(sse_read, sse_write) as session:
            await session.initialize()
            tools_list = await session.list_tools()
            for tool in tools_list.tools:
                print(f"Tool: {tool.name}")
                print(f"  Description: {tool.description}")

if __name__ == "__main__":
    asyncio.run(list_ghidra_tools())
