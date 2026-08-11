"""Advanced MCP techniques — companion to server.py.

Demonstrates:
  - Progress notifications  (ctx.report_progress)  — long-running tools
  - Log notifications       (ctx.info / ctx.warning) — server → client logs
  - Elicitation             (ctx.elicit)            — ask the user mid-tool
  - Streamable HTTP         (run with --http)

Run stdio:  uv run advanced_server.py
Run HTTP:   uv run advanced_server.py --http   (serves on http://localhost:8000/mcp)
"""

import asyncio
import sys

from mcp.server.mcpserver import Context, MCPServer
from pydantic import BaseModel

mcp = MCPServer("task-tracker-advanced")


# ---------------------------------------------------------------------------
# PROGRESS + LOG NOTIFICATIONS
# The client passes a progressToken with the request; the server streams
# progress updates back while the tool is still running.
# ---------------------------------------------------------------------------


@mcp.tool()
async def archive_old_tasks(days: int, ctx: Context) -> str:
    """Archive tasks older than N days (simulated long-running job).

    Args:
        days: Archive tasks older than this many days
    """
    batches = 5
    await ctx.info(f"Starting archive of tasks older than {days} days")

    for i in range(batches):
        await asyncio.sleep(0.3)  # pretend to do real work
        await ctx.report_progress(
            progress=i + 1,
            total=batches,
            message=f"Archived batch {i + 1}/{batches}",
        )

    await ctx.info("Archive complete")
    return f"Archived 5 batches of tasks older than {days} days."


# ---------------------------------------------------------------------------
# ELICITATION — the one current client-side primitive.
# The server pauses mid-tool and asks the USER a structured question.
# ---------------------------------------------------------------------------


class ConfirmDelete(BaseModel):
    confirm: bool


@mcp.tool()
async def delete_all_tasks(ctx: Context) -> str:
    """Delete every task. Asks the user to confirm first."""
    result = await ctx.elicit(
        message="This deletes ALL tasks permanently. Are you sure?",
        schema=ConfirmDelete,
    )
    if result.action == "accept" and result.data and result.data.confirm:
        return "All tasks deleted."  # (demo — wire up real deletion yourself)
    return "Cancelled — nothing was deleted."


if __name__ == "__main__":
    if "--http" in sys.argv:
        # Remote-style transport: HTTP POST + SSE on http://localhost:8000/mcp
        mcp.run(transport="streamable-http")
    else:
        mcp.run(transport="stdio")
