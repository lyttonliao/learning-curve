# `uv` and lock files

## The concept

`pyproject.toml` states broad requirements, such as `pydantic>=2.14.3`. A lock file records "the exact resolved versions that are installed in the project environment"; uv writes it as `uv.lock`, cross-platform, and it "should be checked into version control" so every machine installs the same set ([uv: Structure and files § The lockfile](https://docs.astral.sh/uv/concepts/projects/layout/#the-lockfile)).

`uv run <command>` runs a command in the project's environment, a `.venv` next to `pyproject.toml` ([§ The project environment](https://docs.astral.sh/uv/concepts/projects/layout/#the-project-environment)). Before running, it locks and syncs: "when `uv run` is used, the project is locked and synced before invoking the requested command" ([Locking and syncing § Automatic lock and sync](https://docs.astral.sh/uv/concepts/projects/sync/#automatic-lock-and-sync)). `--locked` turns an out-of-date lock file into an error instead of an update.

Whether the project itself is installed depends on `[build-system]`: without one, uv installs only the dependencies; with one, it builds and installs the project into the environment ([Configuring projects § Build systems](https://docs.astral.sh/uv/concepts/projects/config/#build-systems)). Only an installed package is importable from outside its own directory.

`requires-python` sets the oldest Python the project supports. uv runs "the first Python version that is compatible with the requirement" ([Python versions § Project Python versions](https://docs.astral.sh/uv/concepts/python-versions/#project-python-versions)), and picks only dependency versions that support the same range ([Configuring projects § Python version requirement](https://docs.astral.sh/uv/concepts/projects/config/#python-version-requirement)). For a plugin, that floor is one every user must meet: this repo sets `requires-python = ">=3.12"` (`6c3f50b:pyproject.toml:L4`).

Example: `pyproject.toml` allows any Pydantic from 2.14.3 up. Without a lock file, a user installing next year might get 2.20 and behavior the tests never saw. With `uv.lock`, they get 2.14.3 until someone updates the lock.

## In this repo

### Map

| Piece | Code | Job |
|---|---|---|
| Requirements | `cad193a:pyproject.toml:L1-7` | Python 3.12+, Pydantic 2.14.3+. |
| Build system | `cad193a:pyproject.toml:L9-11` | hatchling, so `learning_curve` is installed and importable. |
| Dev tools | `cad193a:pyproject.toml:L13-18` | mypy, pytest, ruff, in the `dev` group. |
| Lock | `uv.lock` | Exact versions: Pydantic 2.14.3, pytest 9.2.0, mypy 2.4.1, ruff 0.17.5. |

### Traced flow: the hook runs on a user's machine

1. The hook runs `uv run -q --project "${CLAUDE_PLUGIN_ROOT}" python -m learning_curve.course session-end` (`cad193a:hooks/hooks.json:L8`).
2. `--project` points uv at the plugin's `pyproject.toml`, not the user's project. uv locks and syncs the plugin's environment, a no-op when it is current.
3. The build system makes uv install `learning_curve` into that environment (`cad193a:pyproject.toml:L9-11`):

   ```
   [build-system]
   requires = ["hatchling"]
   build-backend = "hatchling.build"
   ```

   so `python -m learning_curve.course` imports from any working directory.

4. Decision: **a build system, not a `PYTHONPATH` prefix** ([ADR 0034](../../decisions/0034-add-a-build-system-instead-of-the-pythonpath-prefix.md), superseding [ADR 0017](../../decisions/0017-pythonpath-prefix-instead-of-a-build-system.md)). Without `[build-system]`, `uv run --project` did not put the package on the import path, so every hook and skill command repeated a `PYTHONPATH` prefix.

Decision: **require Python 3.12, not 3.14** ([ADR 0001](../../decisions/0001-require-python-3-12-not-3-14.md)). Every plugin user needs the required Python; 3.12 is common on user machines and covers every feature used. uv can download a newer one, but forcing that on most users was the cost rejected.

## Footnotes

- An editor checks imports against one interpreter. `.vscode/settings.json` points it at the project's `.venv/bin/python` (`6c3f50b:.vscode/settings.json:L1-3`), so it sees the packages uv installed; pointed at a system Python, it flagged `pydantic` and `pytest` as unresolved (commit `36ca160`).
- How an installed package becomes importable from any folder: [`python -m` and `sys.path`](python-m-and-sys-path.md).
- The first `uv run` on a machine creates the environment, which can take longer than the 1.5-second `SessionEnd` budget; [ADR 0097](../../decisions/0097-rely-on-the-installed-plugin-s-sessionend-hook-and-drop-the.md) names "a slow uv sync" as the risk.

## Sources

- [uv: Structure and files § The lockfile](https://docs.astral.sh/uv/concepts/projects/layout/#the-lockfile), accessed 2026-12-18
- [uv: Structure and files § The project environment](https://docs.astral.sh/uv/concepts/projects/layout/#the-project-environment), accessed 2026-12-18
- [uv: Locking and syncing § Automatic lock and sync](https://docs.astral.sh/uv/concepts/projects/sync/#automatic-lock-and-sync), accessed 2026-12-18
- [uv: Configuring projects § Build systems](https://docs.astral.sh/uv/concepts/projects/config/#build-systems), accessed 2026-12-18
- [uv: Python versions § Project Python versions](https://docs.astral.sh/uv/concepts/python-versions/#project-python-versions), accessed 2026-12-23
- [uv: Configuring projects § Python version requirement](https://docs.astral.sh/uv/concepts/projects/config/#python-version-requirement), accessed 2026-12-23
