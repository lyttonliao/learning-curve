# `uv` and lock files

## The concept

`pyproject.toml` says `pydantic>=2.14.3`, and every Pydantic released since satisfies it. Two machines that install on different days can run different code, and the tests passed on only one of them.

uv turns ranges into one environment in three steps. It *resolves*: it picks one version of every package, direct and transitive, that fits every range, for every Python that `requires-python` allows. It *locks*: it writes the pick to `uv.lock`, one file for every OS and Python ([uv: Resolution § Universal resolution](https://docs.astral.sh/uv/concepts/resolution/#universal-resolution)). It *syncs*: it makes `.venv` hold exactly the locked set. `uv run` does all three before every command ([uv: Locking and syncing § Automatic lock and sync](https://docs.astral.sh/uv/concepts/projects/sync/#automatic-lock-and-sync)). In a scratch project whose lock held attrs 26.1.0, narrowing the range in `pyproject.toml` was enough:

```
$ grep attrs pyproject.toml
    "attrs>=23,<25",
$ uv run python -c 'import attrs; print(attrs.__version__)'
Uninstalled 1 package in 3ms
Installed 1 package in 2ms
24.3.0
$ git diff --stat
 pyproject.toml | 2 +-
 uv.lock        | 8 ++++----
```

No install step ran. `uv run` saw that the lock no longer fit the ranges, resolved again, rewrote `uv.lock`, and downgraded the environment before it ran the command.

**Lock: commit `uv.lock`.** The lock is the only record of what the resolve step picked; `pyproject.toml` alone resolves again, to whatever is newest that day. uv says the lock "should be checked into version control" ([uv: Structure and files § The lockfile](https://docs.astral.sh/uv/concepts/projects/layout/#the-lockfile)). In the scratch project, `attrs>=23` resolved to 26.1.0 today; a clone without the lock gets whatever is newest when it runs.

**Sync: use `--locked` where the lock must not move.** A plain `uv run` updates a stale lock, as above. `--locked` makes it an error instead:

```
$ uv run --locked python -c 1; echo "exit $?"
error: The lockfile at `uv.lock` needs to be updated, but `--locked` was provided. To update the lockfile, run `uv lock`.
exit 2
```

The lock counts as stale only when it no longer fits `pyproject.toml`: a new dependency, or a range that excludes a locked version. A range that still includes it changes nothing ([§ Checking the lockfile](https://docs.astral.sh/uv/concepts/projects/sync/#checking-the-lockfile)).

**Resolve: `requires-python` is a floor every pick must support.** The lock covers every Python from the floor up, so a low floor splits it. With `requires-python = ">=3.7"`, `uv add attrs` locked three versions, each with a marker: 24.2.0 for Python below 3.8, 25.3.0 for 3.8, 26.1.0 for 3.9 and up. By default uv picks the newest version for each supported Python ([uv: Resolution § Multi-version resolution](https://docs.astral.sh/uv/concepts/resolution/#multi-version-resolution)).

**Sync: the floor is not the interpreter.** uv runs "the first Python version that is compatible with the requirement" ([uv: Python versions § Project Python versions](https://docs.astral.sh/uv/concepts/python-versions/#project-python-versions)), and among the Pythons it manages it prefers newer ones ([§ Discovery of Python versions](https://docs.astral.sh/uv/concepts/python-versions/#discovery-of-python-versions)). This repo requires 3.12, and its `.venv` runs 3.14:

```
$ grep requires-python pyproject.toml
requires-python = ">=3.12"
$ uv run python -c 'import sys; print(sys.version.split()[0])'
3.14.7
```

The gate's tests run on 3.14; a user on 3.12 runs code no test ran on 3.12. A `.python-version` file or `--python` picks the interpreter instead.

**Sync: the project itself is installed only with a build system.** Without `[build-system]`, uv installs the dependencies and not the project; with one, it builds and installs the project into `.venv` ([uv: Configuring projects § Build systems](https://docs.astral.sh/uv/concepts/projects/config/#build-systems)). Only an installed package imports from outside its own folder; [`python -m` and `sys.path`](python-m-and-sys-path.md) shows why.

This repo runs every hook command in the plugin's own environment, so uv locks and syncs the plugin's `pyproject.toml`, not the user's project (`6c3f50b:hooks/hooks.json:L8`).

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

- [uv: Resolution § Universal resolution](https://docs.astral.sh/uv/concepts/resolution/#universal-resolution), accessed 2026-12-24
- [uv: Locking and syncing § Automatic lock and sync](https://docs.astral.sh/uv/concepts/projects/sync/#automatic-lock-and-sync), accessed 2026-12-24
- [uv: Locking and syncing § Checking the lockfile](https://docs.astral.sh/uv/concepts/projects/sync/#checking-the-lockfile), accessed 2026-12-24
- [uv: Structure and files § The lockfile](https://docs.astral.sh/uv/concepts/projects/layout/#the-lockfile), accessed 2026-12-24
- [uv: Resolution § Multi-version resolution](https://docs.astral.sh/uv/concepts/resolution/#multi-version-resolution), accessed 2026-12-24
- [uv: Python versions § Project Python versions](https://docs.astral.sh/uv/concepts/python-versions/#project-python-versions), accessed 2026-12-24
- [uv: Python versions § Discovery of Python versions](https://docs.astral.sh/uv/concepts/python-versions/#discovery-of-python-versions), accessed 2026-12-24
- [uv: Configuring projects § Build systems](https://docs.astral.sh/uv/concepts/projects/config/#build-systems), accessed 2026-12-24
