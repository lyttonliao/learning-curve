# Python project tooling

Code that passes on one machine can fail on another, because it ran with other package versions, another interpreter, or checks nobody ran. This chapter is about the tools that make the environment and the bar for "done" the same everywhere.

## The model

A Python project is its code plus an environment to run it in. `pyproject.toml` declares what the code needs as version ranges. A resolver picks one version of each package, a lock file records the pick, and a sync makes the environment, a `.venv` folder, hold exactly that set. Installing the project itself puts it on `sys.path`, the list of folders Python imports from. Then the code is checked without running it: a formatter rewrites its layout, a linter flags suspect patterns, a type checker follows its annotations. Tests run it. One command chains the checks and the tests, and stops at the first failure.

| Part of the model | Question | Section |
|---|---|---|
| Resolve, lock, sync | Will every machine run the same package versions? | `uv` and lock files |
| Import path | Why does an import work in one folder and fail in another? | `python -m` and `sys.path` |
| Layout and patterns | What can a tool catch by reading the code? | ruff |
| Types | Which type errors are caught before the code runs? | mypy strict |
| The chain | What does "done" mean, for a person and for an agent? | One gate command |

Every hook and skill command here runs through `uv run` inside the plugin's own environment, on the user's machine, so a gap in this setup reaches users, not only developers (`6c3f50b:hooks/hooks.json:L8`).

## Sections

1. [`uv` and lock files](uv-and-lock-files.md) (used): resolve, lock, sync.
2. [`python -m` and `sys.path`](python-m-and-sys-path.md) (used): the import path.
3. [ruff](ruff.md) (used): layout and patterns.
4. [mypy strict](mypy-strict.md) (used): types.
5. [One gate command](one-gate-command.md) (used): the chain.

## Sources

None; each section cites its own.
