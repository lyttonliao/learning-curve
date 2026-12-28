# Python project tooling

Code that passes on one machine can fail on another, because it ran with other package versions, another interpreter, or checks nobody ran. A project's tooling makes the environment and the bar for "done" the same everywhere.

## The model

A Python project is its code plus an environment to run it in, and its tooling has three jobs. **Build the environment:** `pyproject.toml` declares what the code needs as ranges; a project manager resolves them to one version of each package, records the pick in a lock file, and syncs a `.venv` folder to exactly that set. **Find the code:** Python imports from `sys.path`, a list of folders built at startup, so installing the project is what makes it importable from anywhere. **Check the code:** a formatter rewrites its layout, a linter flags suspect patterns, a type checker follows its annotations, all without running it; the tests run it. One command chains the checks and the tests, and stops at the first failure.

This repo's hooks and skills run through `uv run` inside the plugin's own environment, on the user's machine, so a gap in this setup reaches users, not only developers (`6c3f50b:hooks/hooks.json:L8`).

## Sections

| Part of the model | Question | Section |
|---|---|---|
| Build the environment | Will every machine run the same package versions? | `uv` and lock files |
| Find the code | Why does an import work in one folder and fail in another? | `python -m` and `sys.path` |
| Check: layout and patterns | What can a tool catch by reading the code? | ruff |
| Check: types | Which type errors are caught before the code runs? | mypy strict |
| Check: the chain | What does "done" mean, for a person and for an agent? | One gate command |

1. [`uv` and lock files](uv-and-lock-files.md) (used): declare, resolve, lock, sync, run.
2. [`python -m` and `sys.path`](python-m-and-sys-path.md) (used): how the search path is built, searched, and which module runs as `__main__`.
3. [ruff](ruff.md) (used): format, lint, fix.
4. [mypy strict](mypy-strict.md) (used): annotate, infer, check, report.
5. [One gate command](one-gate-command.md) (used): fix, check, test, report, as one line.

## Sources

None; each section cites its own.
