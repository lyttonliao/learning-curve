# Exit codes

## The concept

A script, a CI job or a model runs a command and must decide what to do next: go on, retry or stop. Reading the output to find out is slow and fragile, so every process also hands back one number.

### What an exit status is

The exit status (see [How the shell runs a command line](shell-pitfalls.md)) is a process's answer to "did it work?", passed from the operating system to whatever started it. Its life has three stages:

1. **Set.** The program chooses the number as it ends. In Python, `sys.exit(n)` ends with `n`; `sys.exit("message")` prints the message to stderr and ends with 1; `None`, or reaching the end of the script, ends with 0 ([sys § sys.exit](https://docs.python.org/3.12/library/sys.html#sys.exit)). An exception nobody catches prints a traceback and ends with 1, and `argparse` ends with 2 on a bad command line.
2. **Report.** The parent receives it: a shell stores it in `$?`, and `subprocess.run` puts it in `returncode`.
3. **Branch.** The caller acts on it: zero means success, anything else failure ([Bash Reference Manual § Exit Status](https://www.gnu.org/software/bash/manual/html_node/Exit-Status.html#Exit-Status)). `a && b` runs `b` only after a 0, `a || b` only after a nonzero, and `if` branches the same way.

A checker that exits 1 on a broken JSON file, gating a deploy:

```
$ python check.py good.json && echo "deploying"; echo "exit $?"
deploying
exit 0
$ python check.py bad.json && echo "deploying"; echo "exit $?"
bad.json: Expecting property name enclosed in double quotes: line 2 column 1 (char 2)
exit 1
```

`check.py` ends with `sys.exit(f"{path}: {e}")` on a parse error. The message went to the person; the 1 stopped `&&` from deploying.

**What an exception carries that an exit status does not.** Inside one program, an exception has a type and a message, and a caller can catch `KeyError` but not `ValueError`. Across a process boundary only the number survives:

```
$ python -c 'raise ValueError("x")' 2>/dev/null; echo "exit $?"
exit 1
$ python -c 'raise KeyError("x")' 2>/dev/null; echo "exit $?"
exit 1
```

Both are 1. A caller that needs to know which failure happened needs either distinct codes or output it can parse.

### Rules

**Exit 0 only when the job succeeded.** "Exit codes are how scripts determine whether a program succeeded or failed, so you should report this correctly" ([Command Line Interface Guidelines § The Basics](https://clig.dev/#the-basics)). A command that prints an error and exits 0 tells every caller it worked, and `&&` goes on.

**Use 1 for errors and 2 for a bad command line; leave the high numbers to the shell.** Unix programs "generally use 2 for command line syntax errors and 1 for all other kind of errors" ([sys § sys.exit](https://docs.python.org/3.12/library/sys.html#sys.exit)). The shell sets 126 for a program it found but cannot execute, 127 for one not found, and 128 plus the signal number for one killed by a signal ([Bash Reference Manual § Exit Status](https://www.gnu.org/software/bash/manual/html_node/Exit-Status.html#Exit-Status)): a process killed by `SIGTERM` (15) reads as 143. A program's own codes stay below 126 so a caller can tell them apart.

**`sys.exit` raises; it does not stop the process on the spot.** It raises `SystemExit`, which inherits from `BaseException`, not `Exception`, so `except Exception` lets it through, and `finally` blocks still run ([Built-in Exceptions § SystemExit](https://docs.python.org/3.12/library/exceptions.html#SystemExit)):

```
$ python -c '
import sys
try:
    sys.exit(3)
except Exception:
    print("caught")
finally:
    print("cleanup")'; echo "exit $?"
cleanup
exit 3
```

So a `main` can return its code and one `sys.exit(main(...))` at the top exits with it ([`python -m` entry points](python-m-entry-points.md)); code below never needs to exit.

**The status is one byte.** The parent receives 0 to 255 ([Bash Reference Manual § Exit Status](https://www.gnu.org/software/bash/manual/html_node/Exit-Status.html#Exit-Status)), and the docs warn that values outside 0 to 127 give "undefined results" on most systems ([sys § sys.exit](https://docs.python.org/3.12/library/sys.html#sys.exit)):

```
$ python -c 'import sys; sys.exit(256)'; echo "exit $?"
exit 0
$ python -c 'import sys; sys.exit(-1)'; echo "exit $?"
exit 255
```

A count of failures used as the status turns 256 failures into success.

**Use distinct failure codes only for a caller that branches without reading output.** The guidelines suggest mapping nonzero codes "to the most important failure modes" ([Command Line Interface Guidelines § The Basics](https://clig.dev/#the-basics)). That helps a shell script that retries on one code and stops on another. A caller that parses a structured error body anyway learns the failure's kind from the body, and one failure code is enough.

## In this repo

Every command's caller is a skill, a hook or a test. Every command follows one convention: `main(argv)` returns 0 on success and 1 on any failure, with a JSON error body on stdout; `argparse` exits 2 on a bad line.

### Map

| Command | Codes | Code |
|---|---|---|
| `validate`, `adr`, `notes`, `code` | 0 success; 1 any payload, write or ref failure; 2 usage | `main` returns `int`, e.g. `6c3f50b:learning_curve/adr.py:L93-116` |
| `course` | 0 success; 1 a read, write or value failure; 2 usage; `session-end` 0 even when it fails | `6c3f50b:learning_curve/course.py:L217-251` |
| `transcript` | 0 success; 1 an unreadable file; 2 usage | `6c3f50b:learning_curve/transcript.py:L73-82` |
| `fail` | Prints the errors and returns 1 | `6c3f50b:learning_curve/errors.py:L10-13` |

### Traced flow: `adr` on a bad payload

1. **Set.** `main` returns rather than exits (`6c3f50b:learning_curve/adr.py:L105-108`):

   ```
   try:
       decision = load_decision(args.file, args.root, args.session)
   except PayloadError as e:
       return fail(e.errors)
   ```

   `fail` prints the errors and returns 1 (`6c3f50b:learning_curve/errors.py:L10-13`). One line turns the return into the status (`6c3f50b:learning_curve/adr.py:L119-120`): `sys.exit(main(sys.argv[1:]))`.

   Decision: **entry points return an exit code; only `__main__` exits** ([ADR 0004](../../decisions/0004-cli-entry-points-return-an-exit-code-only-main-exits.md)). A test asserts `main([...]) == 1` without a subprocess. The one exit `main` cannot avoid is `argparse`'s `SystemExit(2)`. `course.main` follows the same contract: **every CLI main returns an exit code, course included** ([ADR 0098](../../decisions/0098-every-cli-main-returns-an-exit-code-course-included.md)), which replaced an earlier choice to return `None` and let failures surface as tracebacks.

2. **Report.** The skill that ran `adr` reads the status from its Bash tool, with the JSON body on stdout.

3. **Branch.** The status says only that it failed; the body's `type` (`json_invalid`, `value_error`, `io_error`, `note_conflict`) says how. Decision: **one code, with the type in the body** ([ADR 0005](../../decisions/0005-validation-errors-print-as-json-on-stdout.md)): the caller is a model that reads the body anyway, so more codes would add nothing.

`session-end` is the one exception to "nonzero on failure": it logs the failure to stderr and returns 0, so a broken hook cannot disturb session exit (`6c3f50b:learning_curve/course.py:L235-244`).

Notes: [Exit codes are a CLI's contract with its caller](../../concepts/exit-codes-are-a-cli-s-contract-with-its-caller.md), [An uncaught exception exits nonzero with a traceback](../../concepts/an-uncaught-exception-exits-nonzero-with-a-traceback.md), [A pipe hides the exit code of the command before it](../../concepts/a-pipe-hides-the-exit-code-of-the-command-before-it.md)

## Footnotes

- The fail-open decision behind `session-end` is in [Hooks](../building-claude-code-plugins/hooks.md).

## Sources

- [sys § sys.exit](https://docs.python.org/3.12/library/sys.html#sys.exit), accessed 2026-12-27
- [Bash Reference Manual § Exit Status](https://www.gnu.org/software/bash/manual/html_node/Exit-Status.html#Exit-Status), accessed 2026-12-27
- [Built-in Exceptions § SystemExit](https://docs.python.org/3.12/library/exceptions.html#SystemExit), accessed 2026-12-27
- [Command Line Interface Guidelines § The Basics](https://clig.dev/#the-basics), accessed 2026-12-27
