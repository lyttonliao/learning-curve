# Session-end hook

The one piece of the plugin that runs without anyone asking, and how it stays out of the way.

## Map

| Piece | Code | Job |
|---|---|---|
| Registration | `hooks/hooks.json` (`dc43fca:hooks/hooks.json:L3-13`) | On `SessionEnd`, run one shell command with a 10-second timeout. |
| Command | `dc43fca:hooks/hooks.json:L8` | Writes a `started` line, runs `course session-end` with stderr appended to `~/.learning-curve/hook.log`, then a `finished exit=<rc>` line. |
| Fail-open entry | `course.main` (`dc43fca:learning_curve/course.py:L219-228`) | Catches every exception from `session_end`, prints one line to stderr, returns. Exit code 0. |
| Capture | `course.session_end` (`dc43fca:learning_curve/course.py:L178-198`) | Opt-in check, copy, queue once (ch1 session path). |

## Traced flow: one session end, good and bad

1. Claude Code runs the command from `hooks.json` and pipes the hook JSON to it on stdin.
2. The shell appends `<time> [<pid>] started` to the log before Python starts (`dc43fca:hooks/hooks.json:L8`).
3. `uv run ... course session-end 2>>"$LOG"`: anything on stderr goes to the log, including a traceback from an import error, which Python's own logging could never record.
4. Good run: `session_end` copies and queues, `main` returns, the shell logs `finished exit=0`.
5. Bad run inside Python, e.g. the transcript file vanished: `shutil.copyfile` raises, `main` catches it (`dc43fca:learning_curve/course.py:L222`) and prints `learning-curve: session-end failed: FileNotFoundError: ...` to stderr, so to the log. Exit is still 0 and the session closes normally.
6. Bad run outside Python, e.g. `uv` missing: the shell's stderr redirect logs the error and `finished exit=127`. Killed at the timeout: `started` with no `finished`.

Compare the other `course` subcommands: `init`, `queue` and `done` let errors raise and exit non-zero, because a user is there to read them. Fail open is only for code nobody is watching.

## Footnotes

- Start and finish markers ([ADR 0019](../../decisions/0019-start-and-finish-markers-in-the-hook-log-skip-rotation-and-a.md)): a `started` without `finished` means the hook was killed. Known gaps: unwritable `$HOME`, no log rotation (about 2 MB per 10,000 sessions).
- `[$$]` is the shell's process id, so two sessions ending at once leave log lines you can pair.
