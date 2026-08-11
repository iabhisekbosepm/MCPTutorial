# MCP Tutorial — Learn the Model Context Protocol by Building

A hands-on, beginner-friendly tutorial for the **Model Context Protocol (MCP)** — the open standard that lets AI applications (Claude Code, Claude Desktop, IDEs, chatbots) connect to external tools and data in a uniform way.

This repo contains two things:

| Part | What it is |
|------|-----------|
| [`index.html`](index.html) | A full interactive tutorial page — open it in your browser and read top to bottom |
| [`task-tracker/`](task-tracker/) | A working Python MCP server (plus clients) you can run, inspect, and connect to Claude |

## Why MCP?

Before MCP, every AI app needed a custom integration for every tool — an M×N problem. MCP turns it into M+N: apps implement the protocol once, tools implement it once, and everything interoperates.

![Why MCP](images/01-why-mcp.svg)

## Architecture in one picture

A **host** (Claude Desktop, Claude Code, your IDE) runs one **client** per connection. Each client talks to one **server** over stdio or Streamable HTTP. Servers expose capabilities; the host decides what the model sees.

![MCP architecture](images/02-architecture.svg)

One host can connect to many servers, and each server brings its own primitives:

![Clients, servers and primitives](images/07-client-servers-primitives.png)

## The three server primitives

Everything a server offers falls into three buckets, each controlled by a different party:

![The three primitives](images/03-primitives.svg)

| Primitive | Who controls it | In this repo |
|-----------|-----------------|--------------|
| **Tools** | The model decides when to call | `add_task`, `complete_task`, `delete_task` |
| **Resources** | The application attaches as context | `tasks://summary`, `tasks://list/{status}` |
| **Prompts** | The user invokes explicitly (slash commands) | `daily_standup` |

## How a tool call actually works

![Tool call flow](images/04-tool-call-flow.svg)

Full sequence including initialization handshake:

![Full tool call sequence](images/06-full-tool-call-sequence.png)

## Quick start

Requires Python ≥ 3.13 and [uv](https://docs.astral.sh/uv/).

```bash
cd task-tracker
uv sync
uv run test_client.py        # exercises tools, resources, and prompts — no AI app needed
```

Everything runs fully offline: no API keys, no network. Tasks persist in `tasks.json` (delete it to reset).

### Advanced demo — progress, logging, elicitation, HTTP

`advanced_server.py` shows the techniques real servers use:

- **Progress notifications** — stream updates while a long tool runs
- **Log notifications** — server → client structured logs
- **Elicitation** — the server pauses mid-tool and asks the *user* a question (e.g. confirm a delete)
- **Streamable HTTP** — same server, served over `http://localhost:8000/mcp`

```bash
uv run advanced_client.py            # watch progress stream in live
uv run advanced_server.py --http     # serve over Streamable HTTP
```

### Inspect visually

The official MCP Inspector gives you a UI to poke at any server:

```bash
npx @modelcontextprotocol/inspector uv run server.py
```

Resources even support autocomplete on URI templates:

![Resource autocomplete in Inspector](images/08-resource-autocomplete.png)

### Connect to Claude Code

```bash
claude mcp add -s user task-tracker -- \
  uv --directory "/ABSOLUTE/PATH/TO/MCP-Tutorial/task-tracker" run server.py
claude mcp list        # should show ✔ Connected
```

Then ask Claude to "add a task" or run `/mcp` to browse what the server exposes. See [`task-tracker/README.md`](task-tracker/README.md) for Claude Desktop config and more options.

## Repo layout

```
MCP-Tutorial/
├── index.html                 # the full tutorial (open in a browser)
├── images/                    # diagrams used by the tutorial and this README
└── task-tracker/
    ├── server.py              # beginner server — all three primitives
    ├── advanced_server.py     # progress, logging, elicitation, HTTP
    ├── test_client.py         # scripted client for the beginner server
    ├── advanced_client.py     # client that renders live progress
    └── README.md              # run/connect instructions in detail
```

## A note on deprecated primitives

Older MCP docs describe **sampling** and **roots** as client-side primitives. These are deprecated — elicitation is the one current client-side primitive. The tutorial covers the history:

![Sampling deprecated](images/05-sampling-deprecated.png)

## Key gotcha worth remembering

For **stdio servers, never `print()` to stdout** — it corrupts the JSON-RPC stream. Log to stderr instead. (See the top of `server.py`.)
