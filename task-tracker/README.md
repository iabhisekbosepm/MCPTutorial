# Task Tracker MCP Server

Beginner example server for the [MCP tutorial](../TUTORIAL.md). Demonstrates all three MCP primitives, fully offline:

| Primitive | Implemented as | Controlled by |
|---|---|---|
| Tools | `add_task`, `complete_task`, `delete_task` | the model |
| Resources | `tasks://summary`, `tasks://list/{status}` | the application |
| Prompts | `daily_standup` | the user |

## Quick demo (no AI app needed)

```bash
uv sync
uv run test_client.py
```

## Advanced demo (progress + log notifications, elicitation, HTTP)

```bash
uv run advanced_client.py                 # watch progress stream in live
uv run advanced_server.py --http          # same server over Streamable HTTP :8000/mcp
```

See [TUTORIAL.md §7–8](../TUTORIAL.md) for sampling/roots/logging deprecation notes and the transport deep dive.

## Visual demo (MCP Inspector)

```bash
npx @modelcontextprotocol/inspector uv run server.py
```

## Connect to Claude Code (CLI)

Register both servers user-scope (available from any directory):

```bash
claude mcp add -s user task-tracker -- \
  uv --directory "/ABSOLUTE/PATH/TO/MCP-Tutorial/task-tracker" run server.py

claude mcp add -s user task-tracker-advanced -- \
  uv --directory "/ABSOLUTE/PATH/TO/MCP-Tutorial/task-tracker" run advanced_server.py
```

Verify and manage:

```bash
claude mcp list                              # both should show ✔ Connected
claude mcp remove -s user task-tracker      # undo
```

Notes:
- `-s user` writes to `~/.claude.json` (all projects). Omit it for local scope (this project only).
- Everything after `--` is the launch command — same one you'd run by hand.
- Restart the Claude Code session (or run `/mcp`) to pick up the new tools.

## Connect to Claude Desktop

See [TUTORIAL.md §5](../TUTORIAL.md) — config JSON and gotchas.

Tasks persist in `tasks.json` (created on first write). Delete it to reset the demo.
