# Building Claude Code plugins

learning-curve ships as a Claude Code plugin: Claude Code loads it, runs its skills when the user types a command, and runs its hook when a session ends. Every other chapter's code is reached through this one. To change where the course is built, what a command is allowed to run, or what happens when a session closes, you edit plugin files, not Python.

## What a plugin is made of

A plugin is "a directory of components, usually with a manifest" ([Plugins overview § Understand what a plugin is](https://code.claude.com/docs/en/plugins#understand-what-a-plugin-is)). The manifest names it; the components are what it adds to Claude Code: skills, subagents, hooks and MCP servers. Each component also works on its own, from `~/.claude/` or a project's `.claude/`. A plugin is the packaging: one unit to install in many projects, version and update ([§ Decide whether you need a plugin](https://code.claude.com/docs/en/plugins#decide-whether-you-need-a-plugin)).

The components split by who starts them:

| Component | Started by | This repo |
|---|---|---|
| Skill | The user's command, or the model when the chat matches its description | 4 skills |
| Subagent | The model, delegating a task to a fresh context | none |
| Hook | A lifecycle event, with no user or model | 1 hook, `SessionEnd` |
| MCP server | Claude Code, which connects to it while the plugin is enabled | none |

## Sections

1. [Manifest and layout](manifest-and-layout.md) (used): what Claude Code loads and from where.
2. [Skills](skills.md) (used): prompts the user or model starts, and what they may run.
3. [Subagents](subagents.md) (context): delegating work to a separate context.
4. [Hooks](hooks.md) (used): commands that run on lifecycle events.
5. [MCP servers](mcp-servers.md) (context): tool servers a plugin starts.
6. [Marketplaces](marketplaces.md) (context): how a plugin is distributed and installed.
7. [Testing and debugging](testing-and-debugging.md) (used): validating a plugin and seeing what its hooks did.

## Sources

- [Plugins overview § Understand what a plugin is](https://code.claude.com/docs/en/plugins#understand-what-a-plugin-is), accessed 2026-12-18
- [Plugins overview § Decide whether you need a plugin](https://code.claude.com/docs/en/plugins#decide-whether-you-need-a-plugin), accessed 2026-12-18
