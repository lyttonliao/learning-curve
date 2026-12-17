# Plugin anatomy

A Claude Code plugin is a folder Claude Code loads: a manifest, skills, hooks, and whatever scripts they call. The core concept is where each piece of behavior goes, and the answer is its trigger:

| Trigger | Home | Here |
|---|---|---|
| An event, with no model and no user | A hook in `hooks/hooks.json` | `SessionEnd` runs `course session-end` (`dc43fca:hooks/hooks.json:L3-13`) |
| The user (or the model) starts a task that needs judgment | A skill: `skills/<name>/SKILL.md`, prose the model follows | `/learning-curve`, `/code-lessons`, `/select`, `decision` |
| A check or write that needs no judgment | A Python CLI the skill or hook calls | `notes`, `adr`, `code refs`, `course` |

So when you add behavior, ask what starts it. If nothing a person does should be needed, it is a hook, and a hook must never break the session it runs in. If it needs the model to read and decide, it is skill prose. If code can decide it, it is a CLI subcommand, and the skill calls it rather than restating its rules.

## Decisions

These read as rules for building a plugin.

| Rule | Decision |
|---|---|
| Behavior that runs without the user needs a hook, and only a plugin ships hooks | [ADR 0022](../../decisions/0022-ship-as-a-claude-code-plugin-not-a-bare-skill.md): a bare skill is instructions only. Chosen: a plugin, at the cost of a manifest and hook registration to maintain. |
| Decide who may start each skill | [ADR 0054](../../decisions/0054-learning-curve-runs-only-when-the-user-types-it.md): a skill's `description` lets the model start it on its own. Chosen: `disable-model-invocation: true` for a review, a sit-down activity. `decision` keeps model invocation, since logging one decision is a one-off and writing still waits for the user's yes. |
| A prompt lives in the skill that sends it | [ADR 0043](../../decisions/0043-write-the-extraction-prompt-inside-the-skill-not-a-separate.md): a separate `prompts/` file is one more thing to keep in sync. Chosen: the extraction prompt is part of the skill. |
| A hook never breaks the host: fail open | [ADR 0015](../../decisions/0015-the-sessionend-hook-fails-open.md): a crashing hook could disturb session exit. Chosen: `session-end` catches every exception, reports it on stderr and exits 0. Missing one capture is cheaper than a broken workflow. |
| Failing open needs a log that sees failures your code cannot | [ADR 0018](../../decisions/0018-log-hook-failures-by-redirecting-stderr-in-hooks-json.md): logging from Python misses a crash before `main` runs (bad import, missing `uv`). Chosen: a shell redirect in `hooks.json` appends stderr to `~/.learning-curve/hook.log`. |

## Code it spans

1. [Manifest and skills](manifest-and-skills.md): `.claude-plugin/plugin.json`, `skills/*/SKILL.md`.
2. [Session-end hook](session-end-hook.md): `hooks/hooks.json`, `learning_curve/course.py`.
