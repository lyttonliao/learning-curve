# Hooks

## The concept

A hook is a handler Claude Code runs at a point in its lifecycle, with no user or model asking. The configuration nests three levels ([Hooks reference § Configuration](https://code.claude.com/docs/en/hooks#configuration)): a **hook event** (the lifecycle point, such as `PreToolUse` or `SessionEnd`), a **matcher group** that filters when it fires (such as "for the Bash tool"), and one or more **hook handlers**: a shell command, HTTP endpoint, MCP tool, prompt or agent. In a plugin, hooks live in `hooks/hooks.json` ([Plugin manifest reference § Standard layout](https://code.claude.com/docs/en/plugins-reference#standard-layout)).

**Input.** A command hook gets JSON on stdin: common fields such as `session_id`, `transcript_path`, `cwd` and `hook_event_name`, plus fields for its event ([§ Common input fields](https://code.claude.com/docs/en/hooks#common-input-fields)). The transcript is written asynchronously and may lag the in-memory conversation.

**Output.** The exit code decides what happens to the action that triggered the hook ([§ Exit code output](https://code.claude.com/docs/en/hooks#exit-code-output)): 0 is success, 2 is a blocking error (on events that can block, the action stops), any other code is a non-blocking error and the action proceeds.

**Time.** A command hook may run 600 seconds by default; some events have their own limits, and `SessionEnd` hooks share a 1.5-second budget ([§ Timeouts](https://code.claude.com/docs/en/hooks#timeouts)). At its timeout a hook is cancelled and its output discarded.

**`SessionEnd`** runs when a session ends: on exit, `/clear`, or switching sessions with `/resume`. Its input adds a `reason` field ([§ SessionEnd](https://code.claude.com/docs/en/hooks#sessionend)). It has no decision control: it cannot block the session from ending, and Claude Code discards its JSON output ([§ SessionEnd input](https://code.claude.com/docs/en/hooks#sessionend-input)). Two ways to give it more than 1.5 seconds: a per-hook `timeout` in settings files, which raises the budget up to 60 seconds, or the `CLAUDE_CODE_SESSIONEND_HOOKS_TIMEOUT_MS` environment variable. Timeouts set on plugin-provided hooks don't raise the budget.

Example: a `PreToolUse` hook matched on `Bash` that exits 2 on `rm -rf` stops that command; the same hook on `SessionEnd` could stop nothing.

## In this repo

### Map

| Piece | Code | Job |
|---|---|---|
| Registration | `ea5d59e:hooks/hooks.json:L3-12` | One handler on `SessionEnd`, no matcher, no `timeout`. |
| Command | `ea5d59e:hooks/hooks.json:L8` | Logs `started`, runs `course session-end` with stderr into `~/.learning-curve/hook.log`, logs `finished exit=<rc>`. |
| Fail-open entry | `course.main` (`ea5d59e:learning_curve/course.py:L220-229`) | Catches every exception, prints one line to stderr, returns. |
| Capture | `course.session_end` (`ea5d59e:learning_curve/course.py:L179-199`) | Opt-in check, copy the transcript, queue the session once. |

Why a hook at all: capture has to run at every session end with no one asking. A skill's frontmatter can define hooks ([Skills § Frontmatter reference](https://code.claude.com/docs/en/skills#frontmatter-reference)), but those belong to the skill, not to every session; the plugin ships the hook ([ADR 0022](../../decisions/0022-ship-as-a-claude-code-plugin-not-a-bare-skill.md)).

### Traced flow: one session end

1. The user runs `/clear`. Claude Code runs the command and pipes JSON to it on stdin, shaped like the docs' example:

   ```
   {"session_id": "abc123", "transcript_path": "/Users/.../00893aaf-....jsonl",
    "cwd": "/Users/...", "hook_event_name": "SessionEnd", "reason": "clear"}
   ```

2. The shell logs `started`, then runs Python with stderr appended to the log (`ea5d59e:hooks/hooks.json:L8`):

   ```
   echo "$(date -u +%FT%TZ) [$$] started" >> "$LOG";
   uv run -q --project "${CLAUDE_PLUGIN_ROOT}" python -m learning_curve.course session-end 2>>"$LOG";
   rc=$?; echo "$(date -u +%FT%TZ) [$$] finished exit=$rc" >> "$LOG";
   ```

   Decision: **log from the shell, not from Python** ([ADR 0018](../../decisions/0018-log-hook-failures-by-redirecting-stderr-in-hooks-json.md)). Python logging would miss a crash before `main` runs, such as an import error or a missing `uv`. The redirect in `hooks.json` catches those too.

3. `session_end` uses three input fields (`ea5d59e:learning_curve/course.py:L187-191`):

   ```
   course = Path(payload["cwd"]) / _COURSE_DIR
   if not course.is_dir():
       return
   session_id = payload["session_id"]
   shutil.copyfile(payload["transcript_path"], transcript_path(course.parent, session_id))
   ```

   `cwd` decides whether this project opted in; the transcript is copied, then queued once.

4. Anything that raises is caught in `main` (`ea5d59e:learning_curve/course.py:L220-229`):

   ```
   if args.command == "session-end":
       try:
           session_end(json.load(sys.stdin))
       except Exception as e:  # fail open: log and exit 0
           ...
           print(f"{stamp} learning-curve: session-end failed: ...", file=sys.stderr)
       return
   ```

   Decision: **fail open** ([ADR 0015](../../decisions/0015-the-sessionend-hook-fails-open.md)). A crashing hook could disturb session exit. Missing one capture is cheaper than a broken workflow, so `session-end` always exits 0. `SessionEnd` cannot block, so exit 2 would change nothing either. The other `course` subcommands raise and set the exit code (`ea5d59e:learning_curve/course.py:L205-206`).

5. The hook has 1.5 seconds. Decision: **one hook, the plugin's** ([ADR 0097](../../decisions/0097-rely-on-the-installed-plugin-s-sessionend-hook-and-drop-the.md)). A second copy of the hook in local settings had a 10-second timeout, but every session then ran both hooks, and 3 of 18 sessions were queued twice. With the local copy gone, the budget falls to 1.5 seconds, since a plugin hook's timeout cannot raise it. The hook takes about 0.1 seconds warm. The plugin hook's own `"timeout": 10` was dropped for the same reason (commit `b59e0d6`).

## Footnotes

- `[$$]` is the shell's process id, so lines from two sessions ending at once can be paired.
- A torn last line in the queue gets a newline before the next entry (`ea5d59e:learning_curve/course.py:L196-199`).

## Sources

- [Hooks reference § Configuration](https://code.claude.com/docs/en/hooks#configuration), accessed 2026-12-18
- [Hooks reference § Common input fields](https://code.claude.com/docs/en/hooks#common-input-fields), accessed 2026-12-18
- [Hooks reference § Exit code output](https://code.claude.com/docs/en/hooks#exit-code-output), accessed 2026-12-18
- [Hooks reference § Timeouts](https://code.claude.com/docs/en/hooks#timeouts), accessed 2026-12-18
- [Hooks reference § SessionEnd](https://code.claude.com/docs/en/hooks#sessionend), accessed 2026-12-18
- [Hooks reference § SessionEnd input](https://code.claude.com/docs/en/hooks#sessionend-input), accessed 2026-12-18
- [Plugin manifest reference § Standard layout](https://code.claude.com/docs/en/plugins-reference#standard-layout), accessed 2026-12-18
