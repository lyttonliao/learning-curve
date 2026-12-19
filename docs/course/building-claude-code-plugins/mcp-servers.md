# MCP servers

## The concept

An MCP (Model Context Protocol) server is a separate process or remote endpoint that offers tools to Claude Code. A plugin can bundle servers, defined in `.mcp.json` at the plugin root or inline under `mcpServers` in `plugin.json` ([Connect Claude Code to tools via MCP § Plugin-provided MCP servers](https://code.claude.com/docs/en/mcp#plugin-provided-mcp-servers)). When the plugin is enabled, Claude Code starts its servers and offers their tools alongside manually configured ones. Installing or uninstalling the plugin adds or removes the servers; `/mcp` can toggle one off without removing the plugin.

Example, from the docs, an `.mcp.json` at the plugin root:

```
{
  "mcpServers": {
    "database-tools": {
      "command": "${CLAUDE_PLUGIN_ROOT}/servers/db-server",
      "args": ["--config", "${CLAUDE_PLUGIN_ROOT}/config.json"],
      "env": {"DB_URL": "${DB_URL}"}
    }
  }
}
```

The tradeoff against a skill calling a CLI, as this repo does: an MCP server is a typed tool Claude calls directly, and it stays connected for the session; a CLI behind `Bash` needs no server process, but each call is a shell command. Both go through the permission rules.

This repo ships no MCP server. Its skills reach Python through `uv run` commands (see [Skills](skills.md)).

## Sources

- [Connect Claude Code to tools via MCP § Plugin-provided MCP servers](https://code.claude.com/docs/en/mcp#plugin-provided-mcp-servers), accessed 2026-12-18
