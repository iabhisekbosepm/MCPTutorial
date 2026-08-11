"""Task Tracker MCP Server — beginner example.

Demonstrates all three MCP server primitives:
  - Tools     (model-controlled)  : add_task, complete_task, delete_task
  - Resources (app-controlled)    : tasks://summary, tasks://list/{status}
  - Prompts   (user-controlled)   : daily_standup

Tasks are stored in tasks.json next to this file, so the demo works
completely offline — no API keys, no network.

Run:  uv run server.py
"""

import json
import logging
from pathlib import Path
from typing import Any

from mcp.server import MCPServer

# For stdio servers NEVER print() to stdout — it corrupts the JSON-RPC
# stream. Log to stderr instead.
logging.basicConfig(level=logging.INFO)
log = logging.getLogger("task-tracker")

mcp = MCPServer(
    "task-tracker",
    instructions="A simple task tracker. Use the tools to manage tasks; "
    "read tasks://summary for a quick overview.",
)

DB_FILE = Path(__file__).parent / "tasks.json"


def load_tasks() -> list[dict[str, Any]]:
    if not DB_FILE.exists():
        return []
    try:
        return json.loads(DB_FILE.read_text())
    except json.JSONDecodeError:
        log.error("tasks.json is corrupted, starting fresh")
        return []


def save_tasks(tasks: list[dict[str, Any]]) -> None:
    DB_FILE.write_text(json.dumps(tasks, indent=2))


# ---------------------------------------------------------------------------
# TOOLS — functions the MODEL decides to call.
# Type hints + docstrings become the tool schema automatically.
# ---------------------------------------------------------------------------


@mcp.tool()
def add_task(title: str, priority: str = "medium") -> str:
    """Add a new task to the tracker.

    Args:
        title: Short description of the task
        priority: One of "low", "medium", "high"
    """
    if priority not in ("low", "medium", "high"):
        return f"Invalid priority '{priority}'. Use low, medium, or high."

    tasks = load_tasks()
    task_id = max((t["id"] for t in tasks), default=0) + 1
    tasks.append({"id": task_id, "title": title, "priority": priority, "done": False})
    save_tasks(tasks)
    log.info("add_task called: #%d %r (priority=%s)", task_id, title, priority)
    return f"Added task #{task_id}: {title} (priority: {priority})"


@mcp.tool()
def complete_task(task_id: int) -> str:
    """Mark a task as completed.

    Args:
        task_id: The numeric id of the task to complete
    """
    tasks = load_tasks()
    for task in tasks:
        if task["id"] == task_id:
            task["done"] = True
            save_tasks(tasks)
            return f"Completed task #{task_id}: {task['title']}"
    return f"No task found with id {task_id}."


@mcp.tool()
def delete_task(task_id: int) -> str:
    """Delete a task permanently.

    Args:
        task_id: The numeric id of the task to delete
    """
    tasks = load_tasks()
    remaining = [t for t in tasks if t["id"] != task_id]
    if len(remaining) == len(tasks):
        return f"No task found with id {task_id}."
    save_tasks(remaining)
    return f"Deleted task #{task_id}."


# ---------------------------------------------------------------------------
# RESOURCES — read-only context the APPLICATION chooses to attach.
# ---------------------------------------------------------------------------


@mcp.resource("tasks://summary", mime_type="text/plain")
def task_summary() -> str:
    """One-line counts of open and completed tasks."""
    tasks = load_tasks()
    open_count = sum(1 for t in tasks if not t["done"])
    done_count = len(tasks) - open_count
    return f"{len(tasks)} tasks total — {open_count} open, {done_count} done."


@mcp.resource("tasks://list/{status}", mime_type="application/json")
def task_list(status: str) -> str:
    """Tasks filtered by status: 'open', 'done', or 'all'."""
    tasks = load_tasks()
    if status == "open":
        tasks = [t for t in tasks if not t["done"]]
    elif status == "done":
        tasks = [t for t in tasks if t["done"]]
    elif status != "all":
        return json.dumps({"error": f"Unknown status '{status}'. Use open, done, or all."})
    return json.dumps(tasks, indent=2)


# ---------------------------------------------------------------------------
# PROMPTS — reusable templates the USER explicitly invokes (slash commands).
# ---------------------------------------------------------------------------


@mcp.prompt()
def daily_standup(name: str = "there") -> str:
    """Generate a standup update from the current task list."""
    return (
        f"Hi, I'm {name}. Read the resource tasks://list/all and write my "
        "daily standup update: what was completed, what is still open "
        "(grouped by priority), and suggest which task to tackle first today."
    )


if __name__ == "__main__":
    mcp.run(transport="stdio")
