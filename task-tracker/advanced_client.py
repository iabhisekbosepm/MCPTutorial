"""Client for advanced_server.py — shows how a client RECEIVES
progress and log notifications while a tool is still running.

Run:  uv run advanced_client.py
"""

import asyncio

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main() -> None:
    params = StdioServerParameters(command="uv", args=["run", "advanced_server.py"])

    # Fires whenever the server sends a log notification (ctx.info / ctx.warning)
    async def on_log(entry) -> None:
        print(f"  [server log/{entry.level}] {entry.data}")

    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write, logging_callback=on_log) as session:
            await session.initialize()

            # Fires on every notifications/progress tied to this call
            async def on_progress(progress, total, message) -> None:
                pct = int(progress / total * 100) if total else 0
                print(f"  [progress] {pct:3d}%  {message}")

            print("Calling archive_old_tasks(days=30)...")
            result = await session.call_tool(
                "archive_old_tasks",
                {"days": 30},
                progress_callback=on_progress,
            )
            print("Result:", result.content[0].text)


if __name__ == "__main__":
    asyncio.run(main())
