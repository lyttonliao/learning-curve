# Python project tooling

Every other chapter's code runs inside an environment that four tools set up and police. `uv` decides which Python and which package versions run, for the developer and for every user of the plugin. `ruff` formats and lints. `mypy` type-checks in strict mode. `pytest` runs the suite. One command runs the last three and is the bar for "done". Knowing what each tool guarantees, and what it does not, tells you which failures you will see before a commit and which only a user will see.

## What the topic is made of

| Tool | Guarantees | Config |
|---|---|---|
| `uv` | The same resolved package versions everywhere, from a lock file | `cad193a:pyproject.toml:L1-18`, `uv.lock` |
| `ruff` | One code style; a chosen set of lint rules | `cad193a:pyproject.toml:L20-24` |
| `mypy` | Type errors caught before run time, under `--strict` | `cad193a:pyproject.toml:L26-28` |
| The gate | All of the above, plus the tests, in one command | `cad193a:README.md:L47` |
| `python -m` | The package imports from any folder, once installed | `6c3f50b:pyproject.toml:L9-11` |

## Sections

1. [`uv` and lock files](uv-and-lock-files.md) (used)
2. [ruff](ruff.md) (used)
3. [mypy strict](mypy-strict.md) (used)
4. [One gate command](one-gate-command.md) (used)
5. [`python -m` and `sys.path`](python-m-and-sys-path.md) (used)

## Sources

None; each section cites its own.
