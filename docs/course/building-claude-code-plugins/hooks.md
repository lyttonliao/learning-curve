# Hooks

## The concept

Some actions must happen every time, not when the model remembers: format a file after each edit, refuse a destructive command, save state when a session closes. An instruction in a prompt is advice Claude weighs. A hook is a command Claude Code itself runs at a fixed point, with no model choosing to.

### What a hook is

A hook is a handler that Claude Code runs at a point in its lifecycle. Its configuration nests three levels ([Hooks reference § Configuration](https://code.claude.com/docs/en/hooks#configuration)): a **hook event**, the lifecycle point, such as `PreToolUse` (before a tool call) or `SessionEnd`; a **matcher group**, which filters when it fires, such as "only for the Bash tool"; and one or more **hook handlers**, which run: a shell command, an HTTP endpoint, an MCP tool, a prompt or an agent. A plugin keeps its hooks in `hooks/hooks.json`, in the same shape as the `hooks` object in `settings.json` ([Add components to a plugin § Hooks](https://code.claude.com/docs/en/plugins/components#hooks)). Its life has four stages:

1. **Register.** Claude Code reads `hooks/hooks.json` when a session loads the plugin. The hooks then fire on their events whether or not any of the plugin's skills is used ([§ When plugin hooks fire](https://code.claude.com/docs/en/plugins/components#when-plugin-hooks-fire)).
2. **Fire and match.** The event fires; the matcher is compared with the event's value, such as the tool name. With no matcher, the group matches every occurrence ([Hooks reference § How a hook resolves](https://code.claude.com/docs/en/hooks#how-a-hook-resolves)).
3. **Run.** A command handler gets JSON on stdin: common fields such as `session_id`, `transcript_path`, `cwd` and `hook_event_name`, plus the event's own fields, such as `tool_name` and `tool_input` ([§ Common input fields](https://code.claude.com/docs/en/hooks#common-input-fields)).
4. **Decide.** The exit code tells Claude Code what to do with the action that fired the hook ([§ Exit code output](https://code.claude.com/docs/en/hooks#exit-code-output)): 0 is success; 2 is a blocking error, which stops the action on events that can block and makes stderr the reason; any other code is a non-blocking error, and the action proceeds.

`hello` registers a `PreToolUse` hook on Bash:

```
"PreToolUse": [
  {
    "matcher": "Bash",
    "hooks": [
      {"type": "command", "command": "\"${CLAUDE_PLUGIN_ROOT}/scripts/block-rm.sh\""}
    ]
  }
]
```

`scripts/block-rm.sh`:

```
#!/bin/sh
# PreToolUse hook: refuse any Bash command that starts with rm -rf.
cmd=$(jq -r '.tool_input.command')
case "$cmd" in
  "rm -rf"*) echo "blocked by hello: $cmd" >&2; exit 2 ;;
esac
exit 0
```

A handler is an ordinary program, so it runs without Claude Code: pipe it the JSON Claude Code would send.

```
$ echo '{"tool_name":"Bash","tool_input":{"command":"ls build"}}' | scripts/block-rm.sh; echo "exit=$?"
exit=0
$ echo '{"tool_name":"Bash","tool_input":{"command":"rm -rf build"}}' | scripts/block-rm.sh; echo "exit=$?"
blocked by hello: rm -rf build
exit=2
```

In a headless session started with `--allowedTools "Bash(rm -rf build)"`, so the permission system would have allowed the command, Claude's Bash call came back as an error and `build/` was still there:

```
PreToolUse:Bash hook error: ["/…/hello/scripts/block-rm.sh"]: blocked by hello: rm -rf build

This hook comes from the hello@inline plugin.
```

**What an instruction does not do.** "Never run `rm -rf`" in `CLAUDE.md` or a skill is text Claude may follow. A hook runs on every matching event, and its exit 2 stopped a call that a permission rule allowed. The docs' rule: if something must hold every time, such as blocking edits to protected files, make it a hook, not a skill ([Add components to a plugin § Skills](https://code.claude.com/docs/en/plugins/components#skills)).

### Rules

**A plugin hook fires in every session the plugin is enabled in.** It does not wait for the plugin to be used. To limit when it runs, narrow its matcher ([§ When plugin hooks fire](https://code.claude.com/docs/en/plugins/components#when-plugin-hooks-fire)). It runs with your user's privileges ([Plugins overview § What an enabled plugin adds to your sessions](https://code.claude.com/docs/en/plugins#what-an-enabled-plugin-adds-to-your-sessions)).

**Event names and matchers are exact and case-sensitive.** `bash` never matches the `Bash` tool ([Automate actions with hooks § Hook not firing](https://code.claude.com/docs/en/hooks-guide#hook-not-firing)). A tool from the plugin's own MCP server is matched by its full name, `mcp__plugin_<plugin>_<server>__<tool>` ([§ Environment, quoting, and matching MCP tools](https://code.claude.com/docs/en/plugins/components#environment-quoting-and-matching-mcp-tools)).

**For more than allow or block, exit 0 and print JSON.** An exit code can only block or stay silent; a JSON object on stdout can also allow, ask the user, change the tool's input or add context for Claude ([§ JSON output](https://code.claude.com/docs/en/hooks#json-output)). On `PreToolUse` the decision goes inside `hookSpecificOutput` ([§ PreToolUse decision control](https://code.claude.com/docs/en/hooks#pretooluse-decision-control)). Print nothing else on stdout, or Claude Code cannot read the object. A Python handler that denies `rm -rf` and says why:

```
call = json.load(sys.stdin)
if "rm -rf" in call["tool_input"].get("command", ""):
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse",
        "permissionDecision": "deny",
        "permissionDecisionReason": "rm -rf is blocked; delete files one by one",
    }}))
```

Registered on `Bash` and run headless with `claude -p --model haiku`, asked to run `rm -rf junk`:

```
The `rm -rf junk` command was blocked by a pre-tool hook ("rm -rf is blocked; delete files one by one"), so I ran `rmdir junk` instead, which removed the directory.
```

The reason reaches Claude, and Claude acts on it: here it found another command that did the same job. A hook guards the commands it matches, not the intent behind them.

**Only exit 2 blocks, and only where the event can block.** Exit 1 is a non-blocking error: the action goes ahead. On `PreToolUse`, a hook that times out does not block the call either, so a stalled hook is no gate ([§ Timeouts](https://code.claude.com/docs/en/hooks#timeouts)), unless the hook sets `"onFailure": "block"`: then a hook that fails to start, crashes or times out blocks the action ([§ Block the action when a hook fails](https://code.claude.com/docs/en/hooks#block-the-action-when-a-hook-fails)). `SessionEnd` has no decision control at all: it cannot stop a session from ending, and its JSON output is discarded ([§ SessionEnd input](https://code.claude.com/docs/en/hooks#sessionend-input)).

**Every hook runs against a clock.** A command hook may run 600 seconds by default; at its timeout it is cancelled and its output discarded. `SessionEnd` hooks share a 1.5-second budget, which runs when the user exits, runs `/clear`, or switches session with `/resume`. A per-hook `timeout` in a settings file raises that budget, up to 60 seconds, but a timeout on a plugin-provided hook does not; `CLAUDE_CODE_SESSIONEND_HOOKS_TIMEOUT_MS` sets it explicitly ([§ Timeouts](https://code.claude.com/docs/en/hooks#timeouts), [§ SessionEnd input](https://code.claude.com/docs/en/hooks#sessionend-input)).

## In this repo

The plugin's one hook captures each session as it ends: it copies the transcript into the project's `.course/` and queues it for a later `/learning-curve` run, with no model call. The repo-wide rule for it is fail open: the hook always exits 0 and reports failures only to its own log.

### Map

| Piece | Code | Job |
|---|---|---|
| Registration | `6c3f50b:hooks/hooks.json:L3-12` | One handler on `SessionEnd`, no matcher, no `timeout`. |
| Command | `6c3f50b:hooks/hooks.json:L8` | Logs `started`, runs `course session-end` with stderr into `~/.learning-curve/hook.log`, logs `finished exit=<rc>`. |
| Fail-open entry | `course.main` (`6c3f50b:learning_curve/course.py:L235-244`) | Catches every exception, prints one line to stderr, returns 0. |
| Capture | `course.session_end` (`6c3f50b:learning_curve/course.py:L194-214`) | Opt-in check, copy the transcript, queue the session once. |

Why a hook at all: capture has to run at every session end with no one asking. A bare skill is instructions only and cannot ship a hook; a plugin bundles both ([ADR 0022](../../decisions/0022-ship-as-a-claude-code-plugin-not-a-bare-skill.md)).

### Traced flow: one session end

1. **Fire.** The user runs `/clear`. `SessionEnd` fires with reason `clear`; the group has no matcher, so it matches every reason.

2. **Run.** Claude Code runs the command with JSON on stdin, shaped like the docs' example ([§ SessionEnd input](https://code.claude.com/docs/en/hooks#sessionend-input)):

   ```
   {"session_id": "abc123", "transcript_path": "/Users/.../00893aaf-....jsonl",
    "cwd": "/Users/...", "hook_event_name": "SessionEnd", "reason": "clear"}
   ```

   The shell logs `started`, then runs Python with stderr appended to the log. The one-line command, split here for reading (`6c3f50b:hooks/hooks.json:L8`):

   ```
   LOG="$HOME/.learning-curve/hook.log"; mkdir -p "$HOME/.learning-curve" && {
     echo "$(date -u +%FT%TZ) [$$] started" >> "$LOG";
     uv run -q --project "${CLAUDE_PLUGIN_ROOT}" python -m learning_curve.course session-end 2>>"$LOG";
     rc=$?; echo "$(date -u +%FT%TZ) [$$] finished exit=$rc" >> "$LOG"; }
   ```

   Decision: **log from the shell, not from Python** ([ADR 0018](../../decisions/0018-log-hook-failures-by-redirecting-stderr-in-hooks-json.md)). Python logging would miss a failure before `main` runs, such as an import error or a missing `uv`. The redirect in `hooks.json` catches those too.

3. **Use the input.** `session_end` reads three fields (`6c3f50b:learning_curve/course.py:L202-206`):

   ```
   course = Path(payload["cwd"]) / _COURSE_DIR
   if not course.is_dir():
       return
   session_id = payload["session_id"]
   shutil.copyfile(payload["transcript_path"], transcript_path(course.parent, session_id))
   ```

   `cwd` decides whether this project opted in; the transcript is copied, then queued once.

4. **Decide.** Anything that raises is caught in `main` (`6c3f50b:learning_curve/course.py:L235-244`):

   ```
   if args.command == "session-end":
       try:
           session_end(json.load(sys.stdin))
       except Exception as e:  # fail open: log and exit 0
           ...
       return 0
   ```

   Decision: **fail open** ([ADR 0015](../../decisions/0015-the-sessionend-hook-fails-open.md)). A crashing hook could disturb session exit. Missing one capture is cheaper than a broken workflow, so `session-end` always exits 0; `SessionEnd` cannot block, so exit 2 would change nothing either. The other `course` subcommands return 1 with JSON errors (`6c3f50b:learning_curve/course.py:L245-251`).

5. **Clock.** The hook has the 1.5-second budget. Decision: **one hook, the plugin's** ([ADR 0097](../../decisions/0097-rely-on-the-installed-plugin-s-sessionend-hook-and-drop-the.md)). A second copy in local settings had a 10-second timeout, but every session then ran both hooks, and 3 of 18 sessions were queued twice. With the local copy gone, the budget falls to 1.5 seconds, since a plugin hook's timeout cannot raise it; the hook takes about 0.1 seconds warm. The plugin hook's own `"timeout": 10` was dropped for the same reason (commit `b59e0d6`).

Notes: [A hook on the exit path fails open](../../concepts/a-hook-on-the-exit-path-fails-open.md), [SessionEnd hooks share a 1.5 s budget that a plugin `timeout` cannot raise](../../concepts/sessionend-hooks-share-a-1-5-s-budget-that-a-plugin-timeout.md), [A SessionEnd hook cannot show the user anything](../../concepts/a-sessionend-hook-cannot-show-the-user-anything.md), [`/clear` ends a session; `/compact` keeps it](../../concepts/clear-ends-a-session-compact-keeps-it.md), [A resumed session ends twice: copy again, queue once](../../concepts/a-resumed-session-ends-twice-copy-again-queue-once.md)

## Footnotes

- A shell-form `command` (no `args`) runs through a shell: A `command` with no `args` runs through a shell, so wrap `${CLAUDE_PLUGIN_ROOT}` paths in double quotes, as `hello` does, to keep a path with spaces one word. With `args`, each element is passed as one argument and needs no quoting. The hook process also gets `CLAUDE_PLUGIN_ROOT` and `CLAUDE_PLUGIN_DATA` in its environment ([Hooks reference § Hook handler fields](https://code.claude.com/docs/en/hooks#hook-handler-fields)).
- `[$$]` is the shell's process id, so lines from two sessions ending at once can be paired.
- `rc=$?` is read first, before any other command, which would overwrite `$?` (`6c3f50b:hooks/hooks.json:L8`).
- A torn last line in the queue gets a newline before the next entry (`6c3f50b:learning_curve/course.py:L211-214`).
- A resumed session ends again under the same id: `session_end` copies the longer transcript but keeps one queue entry (`6c3f50b:learning_curve/course.py:L206-208`).
- `/compact` keeps the session, so `SessionEnd` does not fire; `/clear` starts a new one, so it does (`6c3f50b:DESIGN.md:L140`).

## Sources

- [Hooks reference § JSON output](https://code.claude.com/docs/en/hooks#json-output), accessed 2026-12-27
- [Hooks reference § PreToolUse decision control](https://code.claude.com/docs/en/hooks#pretooluse-decision-control), accessed 2026-12-27
- [Hooks reference § Hook handler fields](https://code.claude.com/docs/en/hooks#hook-handler-fields), accessed 2026-12-27
- [Hooks reference § Configuration](https://code.claude.com/docs/en/hooks#configuration), accessed 2026-12-27
- [Hooks reference § How a hook resolves](https://code.claude.com/docs/en/hooks#how-a-hook-resolves), accessed 2026-12-27
- [Hooks reference § Common input fields](https://code.claude.com/docs/en/hooks#common-input-fields), accessed 2026-12-27
- [Hooks reference § Exit code output](https://code.claude.com/docs/en/hooks#exit-code-output), accessed 2026-12-27
- [Hooks reference § Timeouts](https://code.claude.com/docs/en/hooks#timeouts), accessed 2026-12-27
- [Hooks reference § Block the action when a hook fails](https://code.claude.com/docs/en/hooks#block-the-action-when-a-hook-fails), accessed 2026-12-27
- [Hooks reference § SessionEnd input](https://code.claude.com/docs/en/hooks#sessionend-input), accessed 2026-12-27
- [Automate actions with hooks § Hook not firing](https://code.claude.com/docs/en/hooks-guide#hook-not-firing), accessed 2026-12-27
- [Add components to a plugin § Hooks](https://code.claude.com/docs/en/plugins/components#hooks), accessed 2026-12-27
- [Add components to a plugin § When plugin hooks fire](https://code.claude.com/docs/en/plugins/components#when-plugin-hooks-fire), accessed 2026-12-27
- [Add components to a plugin § Environment, quoting, and matching MCP tools](https://code.claude.com/docs/en/plugins/components#environment-quoting-and-matching-mcp-tools), accessed 2026-12-27
- [Add components to a plugin § Skills](https://code.claude.com/docs/en/plugins/components#skills), accessed 2026-12-27
- [Plugins overview § What an enabled plugin adds to your sessions](https://code.claude.com/docs/en/plugins#what-an-enabled-plugin-adds-to-your-sessions), accessed 2026-12-27
