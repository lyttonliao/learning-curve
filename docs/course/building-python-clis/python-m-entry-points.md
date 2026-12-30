# `python -m` entry points

## The concept

A command written in Python is a module with two jobs: run as a command when the shell starts it, and be imported by a test that calls its functions. Importing it must not run the command.

### What an entry point is

An *entry point* is the code that runs first when a program starts, and that turns argv into a call to the program's logic. In Python it has four stages:

1. **Start.** `python -m pkg.mod a b` searches `sys.path` for the module `pkg.mod` and runs it as the top-level module, named `'__main__'` ([Command line and environment § -m](https://docs.python.org/3.12/using/cmdline.html#cmdoption-m); how the search works is in [`python -m` and `sys.path`](../python-project-tooling/python-m-and-sys-path.md)). `sys.argv` is the argv the shell built: `sys.argv[0]` is the module's file path, and the words after the module name follow ([sys § sys.argv](https://docs.python.org/3.12/library/sys.html#sys.argv)).
2. **Guard.** Every module has a `__name__`: its own dotted name when imported, `'__main__'` when it is the one Python started ([__main__ § `__name__ == '__main__'`](https://docs.python.org/3.12/library/__main__.html#name-main)). `if __name__ == "__main__":` is true only in the second case, so code under it runs for the command and not for an import.
3. **Call.** The guarded block calls a function, by convention `main`, with the arguments.
4. **Exit.** `main` returns an exit status, and `sys.exit` ends the process with it.

A module written this way, `greet.py`:

```
import sys
from collections.abc import Sequence


def main(argv: Sequence[str]) -> int:
    print("hello", *argv)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
```

Run as a command, and imported by a test:

```
$ python -m greet Ada Grace; echo "exit $?"
hello Ada Grace
exit 0
$ python -c 'import greet; print(greet.main(["Ada"]))'
hello Ada
0
```

The import defined `main` and ran nothing; the test then called it with its own argv and read the status as a return value. Without the guard, the last line runs on import too:

```
$ python -c 'import unguarded; print("test runs")'; echo "exit $?"
hello
exit 0
```

`import unguarded` ran the command with the importer's argv and then `sys.exit` ended the process: `test runs` never printed, and the status says all is well.

**What a console script does not do.** A *console script* is the other common way to ship a Python command: when the package is installed, pip writes a small template script that imports `main` and runs `sys.exit(main())` ([__main__ § Packaging Considerations](https://docs.python.org/3.12/library/__main__.html#packaging-considerations)). It gives the command a short name on `PATH`, but only after an install, and it calls `main` with no arguments, so a `main` written for it reads `sys.argv` itself. `python -m` needs nothing beyond an importable package.

### Rules

**Keep the guarded block to one line.** The docs advise "as few statements as possible" under the guard, with the behavior in `main` ([__main__ § Idiomatic usage](https://docs.python.org/3.12/library/__main__.html#idiomatic-usage)). Code written straight under the guard creates module globals that other functions can read by accident, and a test cannot call it.

**Pass argv to `main`; skip `sys.argv[0]`.** `sys.argv[0]` is the program's own path, not an argument:

```
$ python -m argv0 a b
['/…/ep/argv0.py', 'a', 'b']
```

So the guard passes `sys.argv[1:]`, and `main(argv)` never reads `sys.argv` itself. A parser takes the list the same way: `argparse`'s `parse_args(argv)` reads `sys.argv` only when given nothing ([argparse § Beyond sys.argv](https://docs.python.org/3.12/library/argparse.html#beyond-sys-argv)). A test then calls `main(["--check", "payload.json"])` exactly as the shell would, without touching global state.

**Return an int from `main`, never a string.** `sys.exit` treats a string as a failure message: it prints it to stderr and exits 1 ([sys § sys.exit](https://docs.python.org/3.12/library/sys.html#sys.exit)):

```
$ python strret.py; echo "exit $?"
done
exit 1
```

`main` returned `"done"`, meaning success; the caller saw a failure. `None` counts as 0.

## In this repo

All six commands are modules run as `uv run -q --project "${CLAUDE_PLUGIN_ROOT}" python -m learning_curve.<module>`, with no console script and no `__main__.py`. Each ends with the same two lines: `if __name__ == "__main__": sys.exit(main(sys.argv[1:]))`.

### Map

| Piece | Code | Job |
|---|---|---|
| Package | `6c3f50b:pyproject.toml:L9-11` | A build backend, so `uv run` installs `learning_curve` and `-m` can find it |
| Guard | `6c3f50b:learning_curve/notes.py:L81-82`, the same in `validate`, `adr`, `code`, `course`, `transcript` | Passes `sys.argv[1:]` to `main` and exits with its return |
| `main(argv) -> int` | `6c3f50b:learning_curve/notes.py:L17-30` | Parses the list it is given, returns 0 or 1 |
| Tests | `6c3f50b:tests/test_validate.py:L15-16` | Call `main(argv)` directly and assert the code |

### Traced flow: `python -m learning_curve.notes --check payload.json`

1. **Start.** `uv run` sets up the plugin's environment, where `learning_curve` is installed because `pyproject.toml` declares a build backend (`6c3f50b:pyproject.toml:L9-11`). `-m` finds `learning_curve/notes.py` and runs it as `__main__`; its `from learning_curve.cli import ...` resolves because the package is importable (`6c3f50b:learning_curve/notes.py:L10-14`).

   Decision: **a build system, not a `PYTHONPATH` prefix** ([ADR 0034](../../decisions/0034-add-a-build-system-instead-of-the-pythonpath-prefix.md), superseding [ADR 0017](../../decisions/0017-pythonpath-prefix-instead-of-a-build-system.md)). Before it, every command had to set `PYTHONPATH` for `-m` to find the package.

2. **Guard.** The module's last two lines run, because its `__name__` is `'__main__'` (`6c3f50b:learning_curve/notes.py:L81-82`).

3. **Call.** `main` receives `["--check", "payload.json"]` and parses that list, not `sys.argv` (`6c3f50b:learning_curve/notes.py:L25-30`).

4. **Exit.** `main` returns 0 or 1, and `sys.exit` turns it into the status the skill reads. A test calls the same `main` in-process: `test_validate.py`'s helper runs `code = main(argv)` and returns the code with the parsed output (`6c3f50b:tests/test_validate.py:L15-16`).

   Decision: **entry points return an exit code; only `__main__` exits** ([ADR 0004](../../decisions/0004-cli-entry-points-return-an-exit-code-only-main-exits.md)), over a `main` that calls `sys.exit` at each failure, which would make every test catch `SystemExit`.

Notes: [`main(argv) -> int` makes a CLI testable in-process](../../concepts/main-argv-int-makes-a-cli-testable-in-process.md), [`python -m` imports from the current directory](../../concepts/python-m-imports-from-the-current-directory.md)

## Footnotes

- `python -c` sets `sys.argv[0]` to `'-c'`, so the unguarded import above ran `main([])`.

## Sources

- [Command line and environment § -m](https://docs.python.org/3.12/using/cmdline.html#cmdoption-m), accessed 2026-12-27
- [sys § sys.argv](https://docs.python.org/3.12/library/sys.html#sys.argv), accessed 2026-12-27
- [__main__ § `__name__ == '__main__'`](https://docs.python.org/3.12/library/__main__.html#name-main), accessed 2026-12-27
- [__main__ § Packaging Considerations](https://docs.python.org/3.12/library/__main__.html#packaging-considerations), accessed 2026-12-27
- [__main__ § Idiomatic usage](https://docs.python.org/3.12/library/__main__.html#idiomatic-usage), accessed 2026-12-27
- [argparse § Beyond sys.argv](https://docs.python.org/3.12/library/argparse.html#beyond-sys-argv), accessed 2026-12-27
- [sys § sys.exit](https://docs.python.org/3.12/library/sys.html#sys.exit), accessed 2026-12-27
