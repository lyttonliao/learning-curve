# MCP servers

## The concept

Claude can act only through the tools it has. Without a tool for your issue tracker or database, you paste data into chat, or Claude shells out to a CLI and parses its output. An MCP server gives Claude a tool for that system directly.

### What an MCP server is

The Model Context Protocol (MCP) is an open standard for connecting AI applications to tools and data ([Connect Claude Code to tools via MCP](https://code.claude.com/docs/en/mcp#page-title)). An MCP server is a program that offers tools over it: a local process that exchanges JSON-RPC messages over its stdin and stdout (the stdio transport), or a remote HTTP endpoint ([MCP Transports](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports#messages)). Each tool has a name, a description and a JSON Schema for its input; the client lists the tools with `tools/list` and calls one with `tools/call` ([MCP Tools § Listing tools](https://modelcontextprotocol.io/specification/2026-07-28/server/tools#listing-tools)). Claude Code is the client. In a plugin, its life has four stages ([§ Plugin-provided MCP servers](https://code.claude.com/docs/en/mcp#plugin-provided-mcp-servers)):

1. **Declare.** `.mcp.json` at the plugin root, or `mcpServers` in `plugin.json`, names each server and how to start it: `command`, `args` and `env` for a local server, `url` for a remote one.
2. **Connect.** When a session starts with the plugin enabled, Claude Code starts each server and connects. `/mcp` shows it as `plugin:<plugin>:<server>`.
3. **Call.** The server's tools are offered to Claude next to its built-in ones, named `mcp__plugin_<plugin>_<server>__<tool>`; permission rules and hook matchers use that name ([Add components to a plugin § Server names, tool names, and reloads](https://code.claude.com/docs/en/plugins/components#server-names-tool-names-and-reloads)).
4. **Disconnect.** When the session ends, Claude Code stops the server.

`hello` declares one server, `kb`, written with the Python MCP SDK (version 2.4.1):

```
{
  "mcpServers": {
    "kb": {
      "command": "uv",
      "args": ["run", "-q", "--with", "mcp", "python", "${CLAUDE_PLUGIN_ROOT}/scripts/kb_server.py"]
    }
  }
}
```

```
from mcp.server.mcpserver import MCPServer

mcp = MCPServer("kb")
NOTES = {"fixtures": "A fixture builds a test's inputs."}


@mcp.tool()
def lookup(topic: str) -> str:
    """Return the stored note for a topic."""
    return NOTES.get(topic, f"no note on {topic}")


mcp.run()
```

In a headless session asked to look up the note on fixtures, the session's start reported `plugin:hello:kb` as `connected` with one tool, `mcp__plugin_hello_kb__lookup`. Claude called it with `{"topic": "fixtures"}` and got `{"result":"A fixture builds a test's inputs."}`. The debug log shows each stage:

```
MCP server "plugin:hello:kb": Successfully connected (transport: stdio) in 298ms
MCP server "plugin:hello:kb": Calling MCP tool: lookup
MCP server "plugin:hello:kb": Tool 'lookup' completed successfully in 12ms
MCP server "plugin:hello:kb": Sending SIGINT to MCP server process
```

The first version of the server, then named `notes`, imported `mcp.server.fastmcp`, a module that SDK 2.x renamed. The process died at import, and the session went on without it: the server's status was `failed`, the tool was absent, and Claude answered that it had no lookup tool. The debug log held the reason:

```
MCP server "plugin:hello:notes" Server stderr: Traceback (most recent call last): ...
ModuleNotFoundError: No module named 'mcp.server.fastmcp'. ...
MCP server "plugin:hello:notes" Connection failed (CONNECTION_CLOSED): Connection closed
```

**What a CLI behind Bash does not do.** A skill can tell Claude to run a CLI, as this repo's skills do. That needs no server process, but Claude learns the command from the skill's text, each call is a shell command matched by Bash permission rules, and the output is whatever the CLI prints. An MCP tool is listed with a typed input schema, Claude calls it by name, and the server stays connected for the whole session. Choose the CLI for a few commands a skill drives; choose a server for tools Claude should find and call on its own.

### Rules

**Paths go through `${CLAUDE_PLUGIN_ROOT}`, unquoted in `args`.** Claude Code substitutes the path variables in `command`, `args` and `env`, and each `args` element is passed as one argument, so it needs no quoting ([§ Server names, tool names, and reloads](https://code.claude.com/docs/en/plugins/components#server-names-tool-names-and-reloads)). `claude plugin validate` checks each entry's shape: a server with no `command` fails with `mcpServers.notes.command: Invalid input: expected string, received undefined`. It does not start the server: it passed `hello` while the script its entry named did not exist yet.

**A failed server fails quietly and stays failed for a while.** A session does not stop when a server cannot connect; the tools are just missing. When a stdio plugin server's connection failed less than 15 minutes earlier, Claude Code skips the connection ([§ Plugin-provided MCP servers](https://code.claude.com/docs/en/mcp#plugin-provided-mcp-servers)). After the import was fixed, the next run still reported `notes` as failed; renamed to `kb`, the server connected. Check `/mcp` or the debug log before blaming the model.

**Install and uninstall add and remove servers.** A plugin's servers come and go with the plugin, not with `claude mcp` commands; `/mcp` can switch one off without removing the plugin (same section).

This repo ships no MCP server. Its skills reach Python through `uv run` commands (see [Skills](skills.md)).

## Sources

- [Connect Claude Code to tools via MCP](https://code.claude.com/docs/en/mcp#page-title), accessed 2026-12-27
- [Connect Claude Code to tools via MCP § Plugin-provided MCP servers](https://code.claude.com/docs/en/mcp#plugin-provided-mcp-servers), accessed 2026-12-27
- [Add components to a plugin § Server names, tool names, and reloads](https://code.claude.com/docs/en/plugins/components#server-names-tool-names-and-reloads), accessed 2026-12-27
- [MCP Transports § Messages](https://modelcontextprotocol.io/specification/2026-07-28/basic/transports#messages), accessed 2026-12-27
- [MCP Tools § Listing tools](https://modelcontextprotocol.io/specification/2026-07-28/server/tools#listing-tools), accessed 2026-12-27
