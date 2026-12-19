# Testing and debugging

## The concept

A plugin has three places to fail: its configuration does not load, a component does not fire, or a component fires and does the wrong thing. Each has its tool.

- **Configuration.** `claude plugin validate <dir>` is the authoritative manifest check ([Plugin manifest reference § Validate the manifest](https://code.claude.com/docs/en/plugins-reference#validate-the-manifest)). It reports pass, pass with warnings (such as an unknown top-level field that Claude Code strips), or fail (a type mismatch, a missing path). `--strict` turns warnings into failures for CI.
- **Firing.** `/hooks` lists the hooks Claude Code loaded under each event; a hook missing there is not configured where you think ([Automate actions with hooks § Hook not firing](https://code.claude.com/docs/en/hooks-guide#hook-not-firing)).
- **What it did.** `claude --debug` writes hook execution details to `~/.claude/debug/<session-id>.txt`; `--debug-file <path>` picks the path ([Hooks reference § Debug hooks](https://code.claude.com/docs/en/hooks#debug-hooks)). On `SessionEnd` a command hook leaves a `completed with status` line without a duration. Ctrl+O opens the transcript view, which shows a hook's message or failure notice on events that display one ([Automate actions with hooks § Check what a hook did](https://code.claude.com/docs/en/hooks-guide#check-what-a-hook-did)).

The code a hook or skill runs is ordinary code: test it with the language's test runner, by calling its entry point with the input the hook would get.

## In this repo

### Map

| Piece | Code | Job |
|---|---|---|
| Hook log | `ea5d59e:hooks/hooks.json:L8` | `started` and `finished exit=<rc>` lines, plus Python's stderr, in `~/.learning-curve/hook.log`. |
| Hook tests | `ea5d59e:tests/test_course.py:L144-172` | Call `main(["session-end"])` with fake stdin: queues on good input, fails open on a missing transcript or garbage JSON. |

### Traced flow: was the last session captured?

1. Read the log's last lines:

   ```
   2026-12-18T22:30:32Z [63107] started
   2026-12-18T22:30:33Z [63107] finished exit=0
   ```

   One `started`, one `finished exit=0`: one hook ran and Python returned.

2. Read the other outcomes the same way. Decision: **start and finish markers** ([ADR 0019](../../decisions/0019-start-and-finish-markers-in-the-hook-log-skip-rotation-and-a.md)):
   - `started` with no `finished`: the hook was killed, as at the 1.5-second `SessionEnd` budget.
   - `finished exit=0` after a `session-end failed: FileNotFoundError: ...` line: Python failed and failed open (see [Hooks](hooks.md)).
   - `finished exit=127`: the shell could not run `uv`.
   - Two `started` lines with different pids in the same second: two hooks registered, the bug ADR 0097 removed.

3. The tests pin the fail-open contract without a session (`ea5d59e:tests/test_course.py:L158-164`):

   ```
   payload = {"session_id": "s1", "transcript_path": str(tmp_path / "nope"), "cwd": str(tmp_path)}
   monkeypatch.setattr("sys.stdin", io.StringIO(json.dumps(payload)))
   main(["session-end"])  # must not raise
   err = capsys.readouterr().err
   # ISO timestamp, then the exception type, so the log line is self-explanatory.
   assert re.match(r"\d{4}-\d\d-\d\dT.* session-end failed: FileNotFoundError:", err)
   assert pending(tmp_path) == []
   ```

   The payload has the shape of the `SessionEnd` input, so the test exercises the same path the hook does, minus the shell.

## Footnotes

- The repo runs no `claude plugin validate` step. It would check little today: a three-key manifest with no component paths, and the quoting of plugin variables in `hooks.json`.
- The log is never rotated: about 2 MB per 10,000 sessions ([ADR 0019](../../decisions/0019-start-and-finish-markers-in-the-hook-log-skip-rotation-and-a.md)).

## Sources

- [Plugin manifest reference § Validate the manifest](https://code.claude.com/docs/en/plugins-reference#validate-the-manifest), accessed 2026-12-18
- [Automate actions with hooks § Hook not firing](https://code.claude.com/docs/en/hooks-guide#hook-not-firing), accessed 2026-12-18
- [Hooks reference § Debug hooks](https://code.claude.com/docs/en/hooks#debug-hooks), accessed 2026-12-18
- [Automate actions with hooks § Check what a hook did](https://code.claude.com/docs/en/hooks-guide#check-what-a-hook-did), accessed 2026-12-18
