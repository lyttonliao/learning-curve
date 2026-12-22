# Subagents

## The concept

A subagent is a separate Claude instance that the main conversation delegates a task to. It starts with its own context, works with its own tools, and returns a result. The docs list when to delegate ([Create custom subagents § Choose between subagents and main conversation](https://code.claude.com/docs/en/sub-agents#choose-between-subagents-and-main-conversation)):

- Use a subagent when the task produces verbose output you don't need in the main context, when you want specific tool restrictions or permissions, or when the work is self-contained and can return a summary.
- Stay in the main conversation when the task needs back-and-forth, when phases share a lot of context, for a quick targeted change, or when latency matters: a subagent that isn't a fork starts fresh and may need time to gather context.
- Use a skill instead when you want a reusable prompt or workflow that runs in the main conversation's context.

A subagent is a Markdown file with frontmatter. Where it lives decides who sees it, and a name defined in more than one place resolves by priority: managed settings, then the `--agents` flag, then `.claude/agents/` in the project, then `~/.claude/agents/`, then a plugin's `agents/` directory, lowest ([§ Choose the subagent scope](https://code.claude.com/docs/en/sub-agents#choose-the-subagent-scope)). A plugin subagent is namespaced: `agents/review/security.md` in plugin `my-plugin` registers as `my-plugin:review:security`.

Example: a code-review subagent reads 40 files and returns five findings. The main conversation gets the five findings, not the 40 files.

This repo ships no subagents. Its skills are reviews that ask the user at each step, which is the back-and-forth case the docs keep in the main conversation.

## Sources

- [Create custom subagents § Choose between subagents and main conversation](https://code.claude.com/docs/en/sub-agents#choose-between-subagents-and-main-conversation), accessed 2026-12-18
- [Create custom subagents § Choose the subagent scope](https://code.claude.com/docs/en/sub-agents#choose-the-subagent-scope), accessed 2026-12-18
