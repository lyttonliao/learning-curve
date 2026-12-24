# Exit codes

## The concept

A script, a hook or a model runs a command and must decide what to do next: go on, retry, or stop. Reading the output to find out is slow and fragile, so every process also hands back a number.

The exit status the shell keeps in `$?` ([How the shell runs a command line](shell-pitfalls.md)) is the program's answer to "did it work?". Zero means success; any other value means failure. By convention 2 means the command line was wrong and 1 means any other error ([sys § sys.exit](https://docs.python.org/3.12/library/sys.html#sys.exit)). The number is the program's own choice, not the shell's:

```
$ python -c 'import sys; sys.exit("boom")'; echo "exit $?"
boom
exit 1
$ python -m learning_curve.validate --nosuch; echo "exit $?"
python3 -m learning_curve.validate: error: unrecognized arguments: --nosuch
exit 2
```

`sys.exit("boom")` printed the message and chose 1; `argparse` chose 2 for a usage error. The rules below are about who chooses the number, and how many numbers a caller needs.

**Return the status correctly; scripts branch on it.** `&&` runs the next command only after a 0, and a hook or Claude's Bash tool reads the same number ([Command Line Interface Guidelines § The Basics](https://clig.dev/#the-basics)). A command that prints an error and exits 0 tells every caller it worked.

**Choose the number in one place, at the top.** `sys.exit(n)` raises `SystemExit`, which ends the program only if nothing catches it. A `main` that returns the number, and one line `sys.exit(main(...))` that exits with it, keeps everything below testable as a plain function: a test asserts `main([...]) == 1` with no subprocess.

**Use one failure code when the caller reads the body anyway.** Distinct codes help a caller that branches without parsing output. Here the caller is a model that reads the JSON error body, whose `type` names the failure (`json_invalid`, `value_error`, `io_error`), so every failure is 1 ([ADR 0005](../../decisions/0005-validation-errors-print-as-json-on-stdout.md)).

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
