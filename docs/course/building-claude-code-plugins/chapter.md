# Building Claude Code plugins

An agent's extensions, such as standing instructions, automatic actions, delegated workers and tool connections, start as loose files in one project. To use the same set in many projects, hand it to a team, and update it in one place, it has to become one unit that the agent installs, names and loads.

## The model

A Claude Code plugin is a directory of components that Claude Code installs and loads as one unit, and its life has four stages ([Plugins overview § Understand what a plugin is](https://code.claude.com/docs/en/plugins#understand-what-a-plugin-is)):

1. **Write.** You put components at default locations in the directory, plus an optional manifest that names the plugin.
2. **Load.** At session start Claude Code scans those locations and namespaces every component under the plugin's name.
3. **Run.** Each component waits for its own trigger: a skill for the user or Claude to invoke it, a hook for its lifecycle event, a subagent for Claude to delegate to it, an MCP server for the session to start.
4. **Distribute.** A marketplace lists the plugin; users install it by name and receive updates.

Debugging asks which of these stages a component failed to reach. Every section below builds on one of them.

| Component | Runs when | This repo |
|---|---|---|
| Skill | The user types its command, or Claude matches the request to its description | 5 skills |
| Hook | Its lifecycle event fires, with no user or model asking | 1 hook, `SessionEnd` |
| Subagent | Claude delegates a task to it, in a fresh context | Built-in ones, launched by `code-lessons` |
| MCP server | Claude Code starts it with the session; Claude calls its tools | none |

## In this repo

learning-curve is itself a plugin, and every other chapter's code is reached through it: five skills the user types, one hook that captures each session as it ends, and a Python CLI that both run through `uv run --project "${CLAUDE_PLUGIN_ROOT}"`. The repo is also its own marketplace. To change what a command may run, what happens when a session closes, or how the plugin installs, you edit plugin files, not Python.

## Sections

1. [Manifest and layout](manifest-and-layout.md) (used): write and load: what a plugin is, where its parts go, how they find each other.
2. [Skills](skills.md) (used): run: prompts the user or Claude invokes, and what they may run.
3. [Hooks](hooks.md) (used): run: commands Claude Code runs on lifecycle events, and how their exit code decides.
4. [Subagents](subagents.md) (used): run: delegating a task to a separate context and getting back a report.
5. [MCP servers](mcp-servers.md) (context): run: tool servers a plugin starts for the session.
6. [Marketplaces](marketplaces.md) (used): distribute: how a plugin is listed, installed and updated.
7. [Testing and debugging](testing-and-debugging.md) (used): all four: finding the stage a component failed to reach.

The examples ran on Claude Code 2.1.358. The cited docs are the current ones at the access date; Claude Code changes often, so recheck a flag or field before relying on it.

## Sources

- [Plugins overview § Understand what a plugin is](https://code.claude.com/docs/en/plugins#understand-what-a-plugin-is), accessed 2026-12-27
