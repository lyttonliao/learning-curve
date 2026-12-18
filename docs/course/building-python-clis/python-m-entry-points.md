# `python -m` entry points

## The concept

`python -m <module>` searches `sys.path` for the module and runs it as `__main__`; given a package, it runs `<pkg>/__main__.py` ([Command line and environment § -m](https://docs.python.org/3.12/using/cmdline.html#cmdoption-m)). Inside the module, `__name__` is `'__main__'` when run this way and the module's own name when imported.

That is what the `if __name__ == '__main__':` block is for: code that should run only as a script, such as parsing `sys.argv`, stays out of imports, so a test can import the module without running it. The docs' advice: put as few statements as possible in that block, and keep the behavior in a function named `main` ([__main__ § Idiomatic usage](https://docs.python.org/3.12/library/__main__.html#idiomatic-usage)):

```
def main() -> int:
    ...
    return 0

if __name__ == '__main__':
    sys.exit(main())
```

`-m` vs a script path: `python -m pkg.mod` runs the module with the package importable, so absolute imports such as `from pkg.other import x` resolve. `python pkg/mod.py` puts `pkg/` on the path instead, and those imports can fail.

## In this repo

### Map

| Module | Run as | Code |
|---|---|---|
| `learning_curve.validate`, `adr`, `notes`, `code` | `python -m learning_curve.<module>` | `if __name__ == "__main__": sys.exit(main(sys.argv[1:]))` |
| `learning_curve.course`, `transcript` | same | `main(sys.argv[1:])`, no `sys.exit` |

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

- The repo runs on Python 3.14 locally and requires 3.12 or later (`de2a08d:pyproject.toml:L4`, [ADR 0001](../../decisions/0001-require-python-3-12-not-3-14.md)); the cited docs are 3.12's.

## Sources

- [Command line and environment § -m](https://docs.python.org/3.12/using/cmdline.html#cmdoption-m), accessed 2026-12-18
- [__main__ § Idiomatic usage](https://docs.python.org/3.12/library/__main__.html#idiomatic-usage), accessed 2026-12-18
