# Testing and debugging

## The concept

A plugin fails quietly. A misspelled field is ignored, a hook that never fires prints nothing, a server that cannot start leaves its tools missing, and a hook built to fail open exits 0 when it breaks. Debugging a plugin means finding the stage a component failed to reach, with the tool that can see that stage.

### What debugging a plugin is

Every component passes the same four stages, and each has a check that sees it:

1. **Valid.** Before anything loads, `claude plugin validate <dir>` checks the manifest and the frontmatter of every skill, agent and command file ([Create a plugin § Test and debug](https://code.claude.com/docs/en/plugins/create#test-and-debug)). It ends in `Validation passed`, `Validation passed with warnings` or `Validation failed`, and exits 1 on a failure ([Plugin manifest reference § Validate the manifest](https://code.claude.com/docs/en/plugins/manifest-reference#validate-the-manifest)).
2. **Loaded.** In a session, `/plugin` lists what loaded and, on its **Errors** tab, what failed and why. In the shell, `claude --plugin-dir <dir> plugin list` shows a plugin under development with `Status: ✔ loaded` or its load error ([Create a plugin § Test and debug](https://code.claude.com/docs/en/plugins/create#test-and-debug)).
3. **Fired.** `claude --debug-file <path>`, or `--debug` with the log at `~/.claude/debug/<session-id>.txt`, records each hook run with its event, command, plugin, exit status and duration, and each MCP server's connection ([Hooks reference § Debug hooks](https://code.claude.com/docs/en/hooks#debug-hooks)). `/hooks` and `/mcp` show what a running session has registered ([Automate actions with hooks § Hook not firing](https://code.claude.com/docs/en/hooks-guide#hook-not-firing)).
4. **Correct.** What a hook or server does is ordinary code: run it with the input Claude Code sends, and check its effect. Whether the plugin changes Claude's behavior as intended is a separate question, which `claude plugin eval` scores by running test prompts with and without the plugin (same section).

The debug log of one headless session with `hello` loaded, filtered to `hello` (paths shortened):

```
[DEBUG] Loaded inline plugin from path: hello
[DEBUG] Loaded 1 agents from plugin hello default directory
[DEBUG] Loaded 1 skills from plugin hello default directory
[DEBUG] MCP server "plugin:hello:notes": Starting connection with timeout of 30000ms
[ERROR] MCP server "plugin:hello:notes" Connection failed (CONNECTION_CLOSED): Connection closed
[DEBUG] SessionEnd:other [echo ended >> "${CLAUDE_PLUGIN_DATA}/log"] completed with status 0
```

Stages 2 and 3 in one file: the plugin, its agent and its skill loaded; the server started and died, because its script did not exist yet; the `SessionEnd` hook ran and exited 0. In a later session, the `PreToolUse` hook from [Hooks](hooks.md) left a line with its exit status and duration:

```
[DEBUG] Hooks: PreToolUse:Bash ["/…/hello/scripts/block-rm.sh"] (plugin hello@inline) finished with status 2 (31ms)
```

Stage 1 catches some faults before any session starts. A copy of `hello`, `b2`, with the event misspelled as `SessionEnded` in its hooks file:

```
$ claude plugin validate ./b2
...
⚠ Found 1 warning:
  ❯ hooks: hooks.SessionEnded: unknown hook event; entry ignored at runtime
...
✔ Validation passed with warnings
```

**What a unit test does not do.** A test that calls the hook's Python entry point with fake input checks stage 4 only. It skips the shell command in `hooks.json`, the substitution of `${CLAUDE_PLUGIN_ROOT}`, the working directory Claude Code runs it in, and the event's time limit, which are stages 2 and 3. Run the command string itself with `sh -c` from another directory, with the variables exported and the JSON on stdin, or read the debug log of a real session.

### Rules

**A warning passes; CI should run `--strict`.** The misspelled event above exits 0, and the hook would never run. `claude plugin validate --strict` fails it: `✘ Validation failed (--strict treats warnings as errors)`, exit 1 ([§ Validate the manifest](https://code.claude.com/docs/en/plugins/manifest-reference#validate-the-manifest)).

**Validation checks shape, not behavior.** It passed `hello` while the MCP server's script was missing; the failure surfaced only at connection, in the debug log. A green `validate` means the files will load, not that the components work.

**Edits need a reload.** A running session keeps the plugin it loaded. Run `/reload-plugins` after editing files on disk, or start a new session ([Create a plugin § Test and debug](https://code.claude.com/docs/en/plugins/create#test-and-debug)).

**A hook that succeeds is invisible.** A `PostToolUse` hook that exits 0 shows nothing in the transcript, so confirm it ran in the debug log or by what it changed ([Add components to a plugin § Hooks](https://code.claude.com/docs/en/plugins/components#hooks)). For a hook that never fires, check in order: the event name and matcher, which are case-sensitive, then trigger the event on purpose and read the log ([Troubleshoot plugins § Hook loads but never fires](https://code.claude.com/docs/en/plugins/troubleshooting#hook-loads-but-never-fires)).

**Exit 0 proves nothing for a fail-open hook.** A hook built to swallow its errors exits 0 whether it worked or not. Check its effect instead: the file it should have written, the line it should have appended.

## In this repo

The one component with runtime behavior is the fail-open `SessionEnd` hook, so debugging here means telling its outcomes apart without seeing them. The repo's convention is a log the hook command writes itself, plus tests that drive the Python entry point with the hook's input.

### Map

| Piece | Code | Job |
|---|---|---|
| Hook log | `6c3f50b:hooks/hooks.json:L8` | `started` and `finished exit=<rc>` lines, plus Python's stderr, in `~/.learning-curve/hook.log`. |
| Hook tests | `6c3f50b:tests/test_course.py:L144-172` | Call `main(["session-end"])` with fake stdin: queues on good input, fails open on a missing transcript or garbage JSON. |

### Traced flow: was the last session captured?

1. **Fired.** Read the log's last lines. Two headless sessions ended while this section was written:

   ```
   2026-12-27T16:45:55Z [21917] started
   2026-12-27T16:45:55Z [21917] finished exit=0
   2026-12-27T16:45:56Z [21968] started
   2026-12-27T16:45:57Z [21968] finished exit=0
   ```

   Each `started` has its `finished exit=0` under the same process id: the hook ran and Python returned in time. Neither session's directory had opted in, so neither was queued; exit 0 does not tell you which.

2. **Read the other outcomes.** Decision: **start and finish markers** ([ADR 0019](../../decisions/0019-start-and-finish-markers-in-the-hook-log-skip-rotation-and-a.md)). A process killed at its time limit cannot log its own death, but it can log that it started:
   - `started` with no `finished`: the hook was killed, as at the 1.5-second `SessionEnd` budget.
   - `finished exit=0` after a `session-end failed: FileNotFoundError: ...` line: Python failed and failed open (see [Hooks](hooks.md)).
   - `finished exit=127`: the shell could not run `uv`.
   - No `started` line at all: the hook never ran, so it is not registered where you think.
   - Two `started` lines with different process ids in the same second: two hooks registered, the bug [ADR 0097](../../decisions/0097-rely-on-the-installed-plugin-s-sessionend-hook-and-drop-the.md) removed.

3. **Correct.** The tests pin the fail-open contract without a session (`6c3f50b:tests/test_course.py:L154-164`):

   ```
   payload = {"session_id": "s1", "transcript_path": str(tmp_path / "nope"), "cwd": str(tmp_path)}
   monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(payload)))
   main(["session-end"])  # must not raise
   err = capsys.readouterr().err
   # ISO timestamp, then the exception type, so the log line is self-explanatory.
   assert re.match(r"\d{4}-\d\d-\d\dT.* session-end failed: FileNotFoundError:", err)
   assert pending(tmp_path) == []
   ```

   The payload has the shape of the `SessionEnd` input, so the test runs the same Python path the hook does. It checks the effect, an empty queue, not only that nothing raised.

Notes: [A hook that never fires fails silently; check its log](../../concepts/a-hook-that-never-fires-fails-silently-check-its-log.md), [Log a hook's exit status from its shell command, not only from Python](../../concepts/log-a-hook-s-exit-status-from-its-shell-command-not-only-fro.md), [A killed process cannot log its own death](../../concepts/a-killed-process-cannot-log-its-own-death.md), [Run a hook command exactly as Claude Code will](../../concepts/run-a-hook-command-exactly-as-claude-code-will.md)

## Footnotes

- The repo runs no `claude plugin validate` step. Run by hand, it passes with warnings for a missing `author` and marketplace `description`.
- The log is never rotated: about 2 MB per 10,000 sessions ([ADR 0019](../../decisions/0019-start-and-finish-markers-in-the-hook-log-skip-rotation-and-a.md)).
- An `.lsp.json` with an invalid entry still passes `claude plugin validate`; its error shows only in the `/plugin` **Errors** tab ([Add components to a plugin § LSP servers](https://code.claude.com/docs/en/plugins/components#lsp-servers)).

## Sources

- [Create a plugin § Test and debug](https://code.claude.com/docs/en/plugins/create#test-and-debug), accessed 2026-12-27
- [Plugin manifest reference § Validate the manifest](https://code.claude.com/docs/en/plugins/manifest-reference#validate-the-manifest), accessed 2026-12-27
- [Hooks reference § Debug hooks](https://code.claude.com/docs/en/hooks#debug-hooks), accessed 2026-12-27
- [Add components to a plugin § Hooks](https://code.claude.com/docs/en/plugins/components#hooks), accessed 2026-12-27
- [Add components to a plugin § LSP servers](https://code.claude.com/docs/en/plugins/components#lsp-servers), accessed 2026-12-27
- [Automate actions with hooks § Hook not firing](https://code.claude.com/docs/en/hooks-guide#hook-not-firing), accessed 2026-12-27
- [Troubleshoot plugins § Hook loads but never fires](https://code.claude.com/docs/en/plugins/troubleshooting#hook-loads-but-never-fires), accessed 2026-12-27
