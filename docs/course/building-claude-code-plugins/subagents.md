# Subagents

## The concept

A side task, such as searching 40 files or reading a long log, fills the main conversation with output you will not read again, and every later turn carries it. Delegating the task to a separate worker keeps that output out and brings back only the answer.

### What a subagent is

A subagent is a separate assistant with its own context window, its own system prompt and its own tool access, which Claude delegates a task to and gets a result back from ([Create custom subagents](https://code.claude.com/docs/en/sub-agents#page-title)). Its life has four stages:

1. **Define.** A Markdown file: frontmatter names the subagent and says when to use it, and the body is its system prompt ([§ Write subagent files](https://code.claude.com/docs/en/sub-agents#write-subagent-files)). In a plugin, each file under `agents/` is one subagent, named `<plugin>:<name>` ([Add components to a plugin § Agents](https://code.claude.com/docs/en/plugins/components#agents)).
2. **Delegate.** Claude picks a subagent by matching the task to its `description`, or the user names one, as in `@agent-hello:reviewer`. Claude writes a task message that summarizes the job ([§ Understand automatic delegation](https://code.claude.com/docs/en/sub-agents#understand-automatic-delegation)).
3. **Work.** The subagent starts fresh. It has its system prompt, the task message, the `CLAUDE.md` files and a git status snapshot, but not the conversation, the skills already invoked or the files Claude has read ([§ Manage subagent context](https://code.claude.com/docs/en/sub-agents#manage-subagent-context)).
4. **Return.** Its final report comes back to Claude as the result of one tool call. Its own tool calls and their output stay in its context.

`hello`'s `agents/reviewer.md`:

```
---
name: reviewer
description: Reviews changed files for missing tests. Use after code changes.
tools: Read, Grep, Glob
---
You are a reviewer. Read the changed files and list each function that has no test.
```

In a headless session over a project with `calc.py` (functions `add` and `sub`) and `test_calc.py` (one test of `add`), the prompt "Use the hello:reviewer subagent on calc.py and test_calc.py" produced this exchange, abridged:

```
main      Agent(subagent_type="hello:reviewer", prompt="Review the changed files calc.py and test_calc.py ...")
subagent  Read(calc.py)
subagent  Read(test_calc.py)
main      <- final report
main      The hello:reviewer subagent found no bugs in calc.py or test_calc.py, but `sub` has no test
          and `add` is only checked with one happy-path assertion.
```

The two file reads happened in the subagent's context; the main conversation received one report. The same subagent asked to run `pytest` could not, because `tools` lists only Read, Grep and Glob. Its report, as relayed:

```
The hello:reviewer subagent could not run pytest: its tools are Read, Grep and Glob, and none can execute commands. No tests ran and no files changed.
```

**What a skill does not do.** A skill is a prompt that runs in the main conversation: everything it reads stays in the main context, and it sees the whole conversation. A subagent is the reverse: isolated context, a summary back. The docs keep work in the main conversation when it needs back-and-forth, when phases share much context, for a quick targeted change, or when latency matters, since a subagent starts fresh; they delegate when output is verbose, when tool limits should apply, or when the work is self-contained ([§ Choose between subagents and main conversation](https://code.claude.com/docs/en/sub-agents#choose-between-subagents-and-main-conversation)).

### Rules

**The description decides delegation.** Claude delegates on the request, the subagent's `description` and the current context; "use proactively" in the description encourages it ([§ Understand automatic delegation](https://code.claude.com/docs/en/sub-agents#understand-automatic-delegation)).

**The task message is all it knows of the conversation.** A rule the subagent must follow, such as "ignore the `vendor/` directory", goes in the delegation prompt, unless it is already in a `CLAUDE.md` the subagent loads ([§ Manage subagent context](https://code.claude.com/docs/en/sub-agents#manage-subagent-context)). The subagent starts in the main conversation's working directory and shares its files, so two subagents writing the same path overwrite each other ([§ Write subagent files](https://code.claude.com/docs/en/sub-agents#write-subagent-files)).

**`tools` is an allowlist.** The subagent can call only what it lists, as the `pytest` run shows. A plugin subagent ignores `permissionMode`, `hooks` and `mcpServers` in its frontmatter: add those as plugin hooks and MCP servers instead ([Add components to a plugin § Frontmatter fields in plugin agents](https://code.claude.com/docs/en/plugins/components#frontmatter-fields-in-plugin-agents)).

**Only the report comes back, so ask for its shape.** Whatever the subagent saw but did not write in its final message is gone from the main conversation. Ask for the fields you need, such as a path and a pass or fail, in the task.

## In this repo

The repo ships no `agents/` directory. Its one use of subagents is in `code-lessons`, which delegates to the built-in general-purpose subagent through the `Agent` tool, pre-approved in its frontmatter (`6c3f50b:skills/code-lessons/SKILL.md:L5`). With no custom definition, the convention is that the delegation prompt carries everything the subagent needs.

### Map

| Piece | Code | Job |
|---|---|---|
| Grant | `6c3f50b:skills/code-lessons/SKILL.md:L5` | `Agent` in `allowed-tools`: delegating needs no prompt during the invoking turn. |
| Delegate | `6c3f50b:skills/code-lessons/SKILL.md:L32` | One subagent per code area, in parallel, with its full context in the prompt. |
| Work | `6c3f50b:skills/code-lessons/SKILL.md:L34-38` | Read the area's code and history, write candidate notes to a staged file, check them. |
| Return | `6c3f50b:skills/code-lessons/SKILL.md:L39` | Only the staged file's path, the check result and changed updates. |

### Traced flow: one area of `/learning-curve:code-lessons`

1. **Delegate.** After the user approves the list of areas, the skill launches one subagent per area. The prompt carries the commit, the area's paths, the existing notes list, the reader level, the command form and the rules, because "a subagent sees only its prompt and shares the filesystem" (`6c3f50b:skills/code-lessons/SKILL.md:L32`).

   Decision: **one subagent per area** ([ADR 0103](../../decisions/0103-holistic-harvest-fans-out-one-subagent-per-area-history-page.md)). A filter on commit messages could have kept one reader under the size cap, but any filter can drop a terse commit that mattered. Each subagent reads its area's code and every page of its history. The cost: each starts cold, so cost grows with the number of areas.

2. **Work.** Each subagent writes to its own file, `.course/staged/harvest-<sha>-<area>.json`, and runs `notes --check` on it until it passes (`6c3f50b:skills/code-lessons/SKILL.md:L37`). A separate path per area keeps parallel subagents from overwriting each other.

3. **Return.** The report is a path and a pass or fail, not the notes (`6c3f50b:skills/code-lessons/SKILL.md:L39`). The main conversation reads the notes from the staged files, so their full text never passes through a report.

Notes: [A subagent sees only its prompt and shares the filesystem](../../concepts/a-subagent-sees-only-its-prompt-and-shares-the-filesystem.md)

## Footnotes

- Isolation is also why the drift check runs as two parallel subagents: each extracts from the same session without seeing the other's result or the golden set ([ADR 0066](../../decisions/0066-run-the-drift-check-as-two-blind-subagent-extractions.md)).
- When two subagents share a name, the higher-priority location wins: managed settings, then `--agents`, then `.claude/agents/`, then `~/.claude/agents/`, then a plugin's `agents/`, lowest ([§ Choose the subagent scope](https://code.claude.com/docs/en/sub-agents#choose-the-subagent-scope)).
- A subfolder of a plugin's `agents/` is part of the name: `agents/review/security.md` in `my-plugin` is `my-plugin:review:security` (same section).

## Sources

- [Create custom subagents](https://code.claude.com/docs/en/sub-agents#page-title), accessed 2026-12-27
- [Create custom subagents § Write subagent files](https://code.claude.com/docs/en/sub-agents#write-subagent-files), accessed 2026-12-27
- [Create custom subagents § Understand automatic delegation](https://code.claude.com/docs/en/sub-agents#understand-automatic-delegation), accessed 2026-12-27
- [Create custom subagents § Manage subagent context](https://code.claude.com/docs/en/sub-agents#manage-subagent-context), accessed 2026-12-27
- [Create custom subagents § Choose between subagents and main conversation](https://code.claude.com/docs/en/sub-agents#choose-between-subagents-and-main-conversation), accessed 2026-12-27
- [Create custom subagents § Choose the subagent scope](https://code.claude.com/docs/en/sub-agents#choose-the-subagent-scope), accessed 2026-12-27
- [Add components to a plugin § Agents](https://code.claude.com/docs/en/plugins/components#agents), accessed 2026-12-27
- [Add components to a plugin § Frontmatter fields in plugin agents](https://code.claude.com/docs/en/plugins/components#frontmatter-fields-in-plugin-agents), accessed 2026-12-27
