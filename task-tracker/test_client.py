"""Minimal MCP client — proves the server works without any AI app.

It launches server.py as a subprocess (stdio transport), then exercises
all three primitives: tools, resources, and prompts.

Run:  uv run test_client.py
"""

import asyncio

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main() -> None:
    params = StdioServerParameters(command="uv", args=["run", "server.py"])

    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()

            # 1. Tools — discover, then call
            tools = await session.list_tools()
            print("Tools:", [t.name for t in tools.tools])

            result = await session.call_tool(
                "add_task", {"title": "Prepare MCP demo on 10th Aug", "priority": "high"}
            )
            print("add_task ->", result.content[0].text)

            result = await session.call_tool("complete_task", {"task_id": 2})
            print("complete_task ->", result.content[0].text)

            # 2. Resources — read context
            summary = await session.read_resource("tasks://summary")
            print("tasks://summary ->", summary.contents[0].text)

            open_tasks = await session.read_resource("tasks://list/open")
            print("tasks://list/open ->", open_tasks.contents[0].text)

            # 3. Prompts — fetch a template
            prompt = await session.get_prompt("daily_standup", {"name": "Trainee"})
            print("daily_standup ->", prompt.messages[0].content.text)


if __name__ == "__main__":
    asyncio.run(main())
