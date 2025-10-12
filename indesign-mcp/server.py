#!/usr/bin/env python3
"""
InDesign MCP Server
Provides tools for text manipulation in Adobe InDesign via ExtendScript
"""

import asyncio
from typing import Any, Dict, List
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp import types
from tools import list_tools as tools_list, RUNNERS


app = Server("indesign")


@app.list_tools()
async def handle_list_tools() -> List[types.Tool]:
    """List available InDesign tools via tools package"""
    return tools_list()


async def execute_extendscript(script: str) -> Dict[str, Any]:
    """Compatibility wrapper. Actual implementation lives in utils.execute_extendscript."""
    from utils import execute_extendscript as _exec
    return await _exec(script)


@app.call_tool()
async def handle_call_tool(name: str, arguments: Dict[str, Any]) -> List[types.TextContent]:
    """Dispatch tool calls to tool modules"""
    runner = RUNNERS.get(name)
    if not runner:
        return [types.TextContent(type="text", text=f"Unknown tool: {name}")]
    try:
        return await runner(arguments)
    except Exception as e:
        return [types.TextContent(type="text", text=f"Error running tool {name}: {e}")]


async def main():
    async with stdio_server() as streams:
        await app.run(
            streams[0], streams[1], app.create_initialization_options()
        )


if __name__ == "__main__":
    asyncio.run(main())