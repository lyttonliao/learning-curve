# `uv` and lock files

## The concept

A project declares what it needs as ranges, such as `pydantic>=2.14.3`, and every release since satisfies the range. Two machines that install on different days can run different code, and the tests passed on only one of them.

### What a project manager does

A project manager such as uv turns declared ranges into one exact environment, the same on every machine. Its work has five stages:

1. **Declare.** `pyproject.toml` lists the direct dependencies as ranges, and `requires-python` gives the oldest Python the project supports.
2. **Resolve.** uv picks one version of every package, direct and transitive, that fits every range, for every Python from the `requires-python` floor up and for every OS ([uv: Resolution § Universal resolution](https://docs.astral.sh/uv/concepts/resolution/#universal-resolution)).
3. **Lock.** uv writes the pick to `uv.lock`, the *lock file*: unlike `pyproject.toml`, it "contains the exact resolved versions that are installed in the project environment" ([uv: Structure and files § The lockfile](https://docs.astral.sh/uv/concepts/projects/layout/#the-lockfile)).
4. **Sync.** uv makes the virtual environment, a `.venv` folder, hold the locked set. With a build system declared, it also installs the project itself.
5. **Run.** `uv run <cmd>` locks and syncs if needed, then runs the command inside `.venv` ([uv: Locking and syncing § Automatic lock and sync](https://docs.astral.sh/uv/concepts/projects/sync/#automatic-lock-and-sync)).

What holds afterwards: every machine that syncs from the same `uv.lock` has the same package versions. In a scratch project with no `.venv` and no lock, one command does all five stages:

```
$ cat pyproject.toml
[project]
name = "demo"
version = "0.1.0"
requires-python = ">=3.12"
dependencies = ["attrs>=23,<25"]
$ uv run python -c 'import attrs; print(attrs.__version__)'
Using CPython 3.12.11
Creating virtual environment at: .venv
Installed 1 package in 1ms
24.3.0
$ grep -A1 '^name = "attrs"' uv.lock
name = "attrs"
version = "24.3.0"
```

The newest attrs below 25 was picked, written to `uv.lock`, installed, and imported. A range no release satisfies fails at the resolve stage, before anything is installed:

```
$ uv run python -c 'import attrs'      # after changing the range to attrs>=99
  × No solution found when resolving dependencies:
  ╰─▶ Because only attrs<=26.1.0 is available and your project depends
      on attrs>=99, we can conclude that your project's requirements are
      unsatisfiable.
```

**What `pip install -r requirements.txt` does not do.** pip installs what the file lists and leaves everything else in place. In a fresh virtual environment holding attrs and six, `pip install -r requirements.txt` with only `attrs==24.3.0` in it left six installed. `uv sync` removes what the lock does not list, `Uninstalled 1 package ... - six==1.17.0` in the scratch project ([uv: Locking and syncing § Handling of extraneous packages](https://docs.astral.sh/uv/concepts/projects/sync/#handling-of-extraneous-packages)). A compiled `requirements.txt` is also resolved for one platform by default, so a file made on macOS can be wrong on Linux ([uv: Resolution § Platform-specific resolution](https://docs.astral.sh/uv/concepts/resolution/#platform-specific-resolution)); `uv.lock` covers every platform.

### Rules

**Commit `uv.lock`.** The lock is the only record of the resolve; `pyproject.toml` alone resolves again, to whatever is newest that day. uv says the lock "should be checked into version control" ([§ The lockfile](https://docs.astral.sh/uv/concepts/projects/layout/#the-lockfile)). In the scratch project, widening the range to `attrs>=23` kept 24.3.0, because the lock still fit; deleting `uv.lock` and running again installed 26.1.0.

**Use `--locked` where the lock must not move.** A plain `uv run` rewrites a stale lock. `--locked` makes that an error, so CI tests the versions the developer committed:

```
$ uv run --locked python -c 1; echo "exit $?"      # range changed to attrs>=25
error: The lockfile at `uv.lock` needs to be updated, but `--locked` was provided. To update the lockfile, run `uv lock`.
exit 2
```

The lock is stale only when it no longer fits `pyproject.toml`: a new dependency, or a range that excludes a locked version. A range that still includes it changes nothing ([§ Checking the lockfile](https://docs.astral.sh/uv/concepts/projects/sync/#checking-the-lockfile)).

**`requires-python` is a floor every pick must support.** A low floor splits the lock. With `requires-python = ">=3.7"`, `uv lock` locked three attrs versions, each under a marker: 24.2.0 for `python_full_version < '3.8'`, 25.3.0 for `'3.8.*'`, 26.1.0 for `>= '3.9'`. uv prefers the newest version for each supported Python ([uv: Resolution § Multi-version resolution](https://docs.astral.sh/uv/concepts/resolution/#multi-version-resolution)).

**The floor is not the interpreter.** uv uses "the first Python version that is compatible with the requirement" ([uv: Python versions § Project Python versions](https://docs.astral.sh/uv/concepts/python-versions/#project-python-versions)), and prefers newer managed Pythons ([§ Discovery of Python versions](https://docs.astral.sh/uv/concepts/python-versions/#discovery-of-python-versions)). A project that requires 3.12 can run its tests on 3.14 and never on 3.12. A `.python-version` file or `--python` picks the interpreter instead.

**The project itself is installed only with a build system.** Without a `[build-system]` table, uv installs the dependencies and not the project; with one, it builds and installs the project into `.venv` ([uv: Configuring projects § Build systems](https://docs.astral.sh/uv/concepts/projects/config/#build-systems)). Only an installed package imports from outside its own folder; [`python -m` and `sys.path`](python-m-and-sys-path.md) shows why.

## In this repo

The plugin's Python code runs on users' machines, so uv locks and syncs the plugin's own environment, never the user's project. The convention: every hook and skill command is `uv run -q --project "${CLAUDE_PLUGIN_ROOT}" python -m ...` (`6c3f50b:hooks/hooks.json:L8`).

### Map

| Piece | Code | Job |
|---|---|---|
| Declare | `6c3f50b:pyproject.toml:L1-7` | Python 3.12+, Pydantic 2.14.3+. |
| Build system | `6c3f50b:pyproject.toml:L9-11` | hatchling, so sync installs `learning_curve`. |
| Dev tools | `6c3f50b:pyproject.toml:L13-18` | mypy, pytest, ruff, in the `dev` group. |
| Lock | `uv.lock` | Exact versions: Pydantic 2.14.3, pytest 9.2.0, mypy 2.4.1, ruff 0.17.5. |

### Traced flow: the hook runs on a user's machine

1. **Run.** A session ends; Claude Code runs the hook command, whose core is `uv run -q --project "${CLAUDE_PLUGIN_ROOT}" python -m learning_curve.course session-end` (`6c3f50b:hooks/hooks.json:L8`).
2. **Resolve and lock.** `--project` points uv at the plugin's `pyproject.toml`. The committed `uv.lock` still fits it, so nothing is resolved again.
3. **Sync.** uv brings the plugin's `.venv` to the locked set, a no-op when it is current, and installs `learning_curve` because of the build system (`6c3f50b:pyproject.toml:L9-11`):

   ```
   [build-system]
   requires = ["hatchling"]
   build-backend = "hatchling.build"
   ```

4. **Run.** `python -m learning_curve.course` imports the installed package from the user's working directory.

Step 3's build system is [ADR 0034](../../decisions/0034-add-a-build-system-instead-of-the-pythonpath-prefix.md), superseding [ADR 0017](../../decisions/0017-pythonpath-prefix-instead-of-a-build-system.md): without `[build-system]`, `uv run --project` did not put the package on the import path, so every hook and skill command repeated a `PYTHONPATH` prefix.

The floor at `6c3f50b:pyproject.toml:L4` is [ADR 0001](../../decisions/0001-require-python-3-12-not-3-14.md): every plugin user needs the required Python; 3.12 is common on user machines and covers every feature used. Requiring 3.14 would force most users to download a Python through uv. This repo's `.venv` runs 3.14.7, so the tests run above the floor, as the fourth rule warns.

Notes: [A lockfile pins what the manifest only declares](../../concepts/a-lockfile-pins-what-the-manifest-only-declares.md), [`requires-python` sets the floor every user must meet](../../concepts/requires-python-sets-the-floor-every-user-must-meet.md), [`uv run --project` needs the package importable](../../concepts/uv-run-project-needs-the-package-importable.md)

## Footnotes

- An editor checks imports against one interpreter. `.vscode/settings.json` points it at the project's `.venv/bin/python` (`6c3f50b:.vscode/settings.json:L1-3`); pointed at a system Python, it flagged `pydantic` and `pytest` as unresolved (commit `36ca160`).
- `uv run` syncs inexactly: it installs what is missing but keeps extra packages; `uv sync` and `uv run --exact` remove them ([§ Handling of extraneous packages](https://docs.astral.sh/uv/concepts/projects/sync/#handling-of-extraneous-packages)).
- The first `uv run` on a machine creates the environment, which can take longer than the 1.5-second `SessionEnd` budget; [ADR 0097](../../decisions/0097-rely-on-the-installed-plugin-s-sessionend-hook-and-drop-the.md) names "a slow uv sync" as the risk.

## Sources

- [uv: Resolution § Universal resolution](https://docs.astral.sh/uv/concepts/resolution/#universal-resolution), accessed 2026-12-27
- [uv: Structure and files § The lockfile](https://docs.astral.sh/uv/concepts/projects/layout/#the-lockfile), accessed 2026-12-27
- [uv: Locking and syncing § Automatic lock and sync](https://docs.astral.sh/uv/concepts/projects/sync/#automatic-lock-and-sync), accessed 2026-12-27
- [uv: Locking and syncing § Handling of extraneous packages](https://docs.astral.sh/uv/concepts/projects/sync/#handling-of-extraneous-packages), accessed 2026-12-27
- [uv: Resolution § Platform-specific resolution](https://docs.astral.sh/uv/concepts/resolution/#platform-specific-resolution), accessed 2026-12-27
- [uv: Locking and syncing § Checking the lockfile](https://docs.astral.sh/uv/concepts/projects/sync/#checking-the-lockfile), accessed 2026-12-27
- [uv: Resolution § Multi-version resolution](https://docs.astral.sh/uv/concepts/resolution/#multi-version-resolution), accessed 2026-12-27
- [uv: Python versions § Project Python versions](https://docs.astral.sh/uv/concepts/python-versions/#project-python-versions), accessed 2026-12-27
- [uv: Python versions § Discovery of Python versions](https://docs.astral.sh/uv/concepts/python-versions/#discovery-of-python-versions), accessed 2026-12-27
- [uv: Configuring projects § Build systems](https://docs.astral.sh/uv/concepts/projects/config/#build-systems), accessed 2026-12-27
