# Exit codes

## The concept

A process ends with an integer status. Zero means success and any non-zero value failure, "by shells and the like"; Unix programs generally use 2 for command-line syntax errors and 1 for every other error ([sys § sys.exit](https://docs.python.org/3.12/library/sys.html#sys.exit)). Scripts read the status to decide what to do next, so the guidelines say to return it correctly and to map non-zero codes to the most important failure modes ([Command Line Interface Guidelines § The Basics](https://clig.dev/#the-basics)).

In Python, `sys.exit(n)` raises `SystemExit`; it exits only when nothing catches it. `sys.exit(None)` is the same as 0, and `sys.exit("message")` prints the message to stderr and exits 1. `argparse` exits 2 on a usage error.

Where the exit happens matters for testing. A function that calls `sys.exit` deep inside forces a test to catch `SystemExit`. A `main` that *returns* the code and lets one line at the top call `sys.exit(main(...))` keeps everything below it testable as a plain function.

Example: `validate bad.json; echo $?` prints the errors, then `1`. A skill can tell "fix and rerun" (1) from "you typed the command wrong" (2) without parsing text.

## In this repo

### Map

| Command | Codes | Code |
|---|---|---|
| `validate`, `adr`, `notes`, `code` | 0 success, 1 any payload, write or ref failure, 2 usage | `main` returns `int`, `__main__` exits with it |
| `course` | 0 success, 1 a read, write or value failure, 2 usage; `session-end` 0 even when it fails | `main` returns `int` (`883ff48:learning_curve/course.py:L217-251`) |
| `transcript` | 0 success, 1 an unreadable file, 2 usage | `main` returns `int` (`883ff48:learning_curve/transcript.py:L73-82`) |

### Traced flow: `adr` on a bad payload

1. `main` returns rather than exits (`de2a08d:learning_curve/adr.py:L104-107`):

   ```
   try:
       decision = load_decision(args.file, args.root, args.session)
   except PayloadError as e:
       return fail(e.errors)
   ```

   `fail` prints the errors and returns 1 (`de2a08d:learning_curve/cli.py:L26-29`).

2. One line turns the return into the exit status (`de2a08d:learning_curve/adr.py:L118-119`):

   ```
   if __name__ == "__main__":
       sys.exit(main(sys.argv[1:]))
   ```

   Decision: **entry points return an exit code; only `__main__` exits** ([ADR 0004](../../decisions/0004-cli-entry-points-return-an-exit-code-only-main-exits.md)). A test asserts `main([...]) == 1` without a subprocess. The one exit `main` cannot avoid is `argparse`'s `SystemExit(2)`.

3. All failures share code 1, and the JSON body's `type` (`json_invalid`, `value_error`, `io_error`, `note_conflict`) tells them apart ([ADR 0005](../../decisions/0005-validation-errors-print-as-json-on-stdout.md)). The caller is a model that reads the body anyway, so more codes would add nothing.

`course.main` follows the same contract. Decision: **every CLI main returns an exit code, course included** ([ADR 0098](../../decisions/0098-every-cli-main-returns-an-exit-code-course-included.md)), which replaced an earlier choice to return `None` and let failures raise as tracebacks. `session-end` is the one exception: it logs its failure to stderr and returns 0, so a broken hook cannot disturb session exit.

## Footnotes

- `session-end` exits 0 even on failure; see the fail-open decision in [Hooks](../building-claude-code-plugins/hooks.md).

## Sources

- [sys § sys.exit](https://docs.python.org/3.12/library/sys.html#sys.exit), accessed 2026-12-18
- [Command Line Interface Guidelines § The Basics](https://clig.dev/#the-basics), accessed 2026-12-18
