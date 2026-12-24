# `python -m` entry points

## The concept

Each command here is a Python module that must do two jobs: run as a command, and be imported by a test that calls its functions. Importing must not run the command.

Python gives every module a `__name__`. The module Python was started with gets `'__main__'`; a module that is imported gets its own name ([__main__ § `__name__ == '__main__'`](https://docs.python.org/3.12/library/__main__.html#name-main)). The same file sees a different value depending on how it was loaded. With `mod.py` holding `print("__name__ =", __name__)`:

```
$ python mod.py
__name__ = __main__
$ python -c 'import mod'
__name__ = mod
```

So a check on `__name__` tells a module whether it is the command or a library. `python -m <module>` starts a module by name, so it gets `'__main__'` too; how `-m` finds the module is in [`python -m` and `sys.path`](../python-project-tooling/python-m-and-sys-path.md).

**Guard the command code with `if __name__ == "__main__":`.** Code under the guard, such as reading `sys.argv`, runs only when the module is the command. A test imports the module and nothing runs.

**Keep the guarded block to one line.** Put the behavior in a function named `main` and leave as few statements as possible under the guard ([__main__ § Idiomatic usage](https://docs.python.org/3.12/library/__main__.html#idiomatic-usage)):

```
if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
```

**Pass `argv` to `main`; do not read `sys.argv` inside it.** `main(argv)` takes the arguments as a parameter, so a test calls `main(["--check", "payload.json"])` the way the shell would, without changing global state.

## In this repo

### Map

| Module | Run as | Code |
|---|---|---|
| `learning_curve.validate`, `adr`, `notes`, `code`, `course`, `transcript` | `python -m learning_curve.<module>` | `if __name__ == "__main__": sys.exit(main(sys.argv[1:]))` (`6c3f50b:learning_curve/course.py:L272-273`) |

There is no `learning_curve/__main__.py`: each command is one module.

### Traced flow: `python -m learning_curve.notes --check payload.json`

1. `uv run -q --project "${CLAUDE_PLUGIN_ROOT}"` sets up the plugin's environment, where the `learning_curve` package is installed (`de2a08d:pyproject.toml:L9-11` declares the build backend).
2. `-m` finds `learning_curve/notes.py` and runs it as `__main__`. Its imports, `from learning_curve.cli import ...`, resolve because the package is importable (`de2a08d:learning_curve/notes.py:L10-13`).
3. The `__main__` block passes `sys.argv[1:]`, everything after the module name, to `main` (`de2a08d:learning_curve/notes.py:L76-77`):

   ```
   if __name__ == "__main__":
       sys.exit(main(sys.argv[1:]))
   ```

4. `main(argv)` takes the arguments as a parameter rather than reading `sys.argv` itself, so a test calls `main(["--check", str(path)])` directly.

Decision: **a build system, not a `PYTHONPATH` prefix** ([ADR 0034](../../decisions/0034-add-a-build-system-instead-of-the-pythonpath-prefix.md), superseding [ADR 0017](../../decisions/0017-pythonpath-prefix-instead-of-a-build-system.md)). Before it, every command had to set `PYTHONPATH` for `-m` to find the package.

## Footnotes

- The repo requires Python 3.12 or later (`de2a08d:pyproject.toml:L4`, [ADR 0001](../../decisions/0001-require-python-3-12-not-3-14.md)); the cited docs are 3.12's.

## Sources

- [Command line and environment § -m](https://docs.python.org/3.12/using/cmdline.html#cmdoption-m), accessed 2026-12-18
- [__main__ § `__name__ == '__main__'`](https://docs.python.org/3.12/library/__main__.html#name-main), accessed 2026-12-24
- [__main__ § Idiomatic usage](https://docs.python.org/3.12/library/__main__.html#idiomatic-usage), accessed 2026-12-18
