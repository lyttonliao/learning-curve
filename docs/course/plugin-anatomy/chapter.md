# Plugin anatomy

A Claude Code plugin is a folder that Claude Code loads as one unit. Building one means writing up to four parts: a manifest that names it, skills that tell the model what to do, hooks that run on events with no one asking, and the code those two call. This chapter walks through each part as this repo builds it, and the decisions made along the way.

## What goes into a plugin

```
.claude-plugin/plugin.json   manifest
skills/<name>/SKILL.md       one folder per skill
hooks/hooks.json             event hooks
learning_curve/              the Python package skills and hooks run
pyproject.toml, uv.lock      its environment
```

### 1. Manifest

`.claude-plugin/plugin.json` holds the plugin's `name`, `version` and `description` (`dc43fca:.claude-plugin/plugin.json:L1-5`). It lists no skills or hooks: Claude Code finds `skills/` and `hooks/` at their default paths.

### 2. Skills

Each skill is a `SKILL.md`: YAML frontmatter, then a Markdown body that is the prompt. The frontmatter decides how the skill starts and what it may run (`dc43fca:skills/learning-curve/SKILL.md:L1-6`):

- `description`: loaded at startup, so the model knows the skill exists and when it applies.
- `disable-model-invocation: true`: only the user's typed command starts the skill.
- `allowed-tools: Bash(uv run *)`: pre-approves the one command shape the skill runs.

This repo ships four: `learning-curve` (turn queued sessions into notes and ADRs), `code-lessons` (build the course from code), `select` (pick which notes the course covers) and `decision` (log one ADR).

Decisions:

- **Who may start a skill** ([ADR 0054](../../decisions/0054-learning-curve-runs-only-when-the-user-types-it.md)). Without the flag, the model starts a skill whenever the chat matches its `description`. A review is a sit-down activity, so `learning-curve`, `code-lessons` and `select` set `disable-model-invocation: true`. `decision` does not: logging one decision is a one-off, so "log this decision" in chat starts it, and writing still waits for the user's yes.
- **The prompt lives in the skill** ([ADR 0043](../../decisions/0043-write-the-extraction-prompt-inside-the-skill-not-a-separate.md)). The extraction prompt could have been a separate `prompts/extract.md` that the skill references. Chosen: write it in the skill body that sends it, so there is no second file to keep in sync.

### 3. Hooks

`hooks/hooks.json` maps an event to a shell command with a timeout. This repo registers one: on `SessionEnd`, run `course session-end` with a 10-second timeout (`dc43fca:hooks/hooks.json:L3-13`). Claude Code pipes the event as JSON on stdin. A hook is the only part of a plugin that runs with no user and no model, which is why learning-curve is a plugin and not a bare skill: capture has to happen at every session end.

Decisions:

- **Fail open** ([ADR 0015](../../decisions/0015-the-sessionend-hook-fails-open.md)). A crashing or hanging hook could disturb session exit. Chosen: `session-end` catches every exception, reports it on stderr and exits 0. Missing one capture is cheaper than a broken workflow. The user-facing `course` subcommands (`init`, `queue`, `done`) still fail loudly, because someone is there to read the error.
- **Log from the shell, not from Python** ([ADR 0018](../../decisions/0018-log-hook-failures-by-redirecting-stderr-in-hooks-json.md)). Failing open hides failures. Python logging would miss a crash before `main` runs, such as an import error or a missing `uv`. Chosen: the command in `hooks.json` appends stderr to `~/.learning-curve/hook.log`.

### 4. The code skills and hooks call

Skills and hooks are thin: they call one Python package, `learning_curve`, run as `uv run -q --project "${CLAUDE_PLUGIN_ROOT}" python -m learning_curve.<module>` (`dc43fca:skills/learning-curve/SKILL.md:L14`). `CLAUDE_PLUGIN_ROOT` is the plugin's install path, and `--project` makes `uv` use the plugin's own `pyproject.toml` and lock file (`dc43fca:pyproject.toml:L1-7`) while the working directory stays the user's project. The plugin brings its environment with it; the user's project needs no Python setup.

### Where new behavior goes

The four parts give a test for any new feature: ask what starts it.

| Started by | Part | Example |
|---|---|---|
| An event, with no user and no model | Hook | `SessionEnd` copies and queues the transcript |
| A request that needs judgment | Skill | `/learning-curve` decides which concepts matter |
| A check or write code can decide | CLI module | `notes` validates citations and writes every note or none |

## Code it spans

1. [Manifest and skills](manifest-and-skills.md): `.claude-plugin/plugin.json`, `skills/*/SKILL.md`.
2. [Session-end hook](session-end-hook.md): `hooks/hooks.json`, `learning_curve/course.py`.
