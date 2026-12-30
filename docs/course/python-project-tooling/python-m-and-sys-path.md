# `python -m` and `sys.path`

## The concept

A command that imports the project works from the repo folder and fails with `ModuleNotFoundError` from any other. Nothing in the code changed; where Python looked for it did.

### What the module search path is

`import pkg` succeeds only if Python finds `pkg` in one of the folders listed in `sys.path`, the *module search path*. How a program starts decides that list, and the list decides every import. Three stages:

1. **Build the path.** At startup Python fills `sys.path` in order ([The initialization of the `sys.path` module search path](https://docs.python.org/3.12/library/sys_path_init.html#sys-path-init)). The first entry depends on how the program started: the folder holding the script for `python dir/file.py`, the current directory for `python -m`, `-c` or the interactive shell. Then come `PYTHONPATH`, the standard library, and `site-packages`, where installed packages live.
2. **Search.** Each `import` walks the list from the front and takes the first match.
3. **Run.** The module Python was started with runs as the *top-level code environment*, and its `__name__` is `'__main__'`; an imported module's `__name__` is its own dotted name ([`__main__` § `__name__ == '__main__'`](https://docs.python.org/3.12/library/__main__.html#name-main)). `python -m pkg.b` means "search `sys.path` for the named module and execute its contents as the `__main__` module" ([Command line § -m](https://docs.python.org/3.12/using/cmdline.html#cmdoption-m)).

In a scratch folder `pm/` holding a package `pkg/`, where `pkg/b.py` prints its first path entry and `__name__`, then runs `from pkg import a`:

```
$ python -m pkg.b
sys.path[0] = /…/pm
__name__ = __main__
imported 1
```

The first entry is the current folder, which holds `pkg/`, so the import finds it. The same file started by path fails:

```
$ python pkg/b.py
sys.path[0] = /…/pm/pkg
__name__ = __main__
ModuleNotFoundError: No module named 'pkg'
```

Now the first entry is `pkg/` itself, and nothing named `pkg` is inside it.

**What Node's `require` does not share.** Node resolves a bare `require('bar')` from the importing file: it looks in `node_modules` next to that file, then in each parent folder up to the root ([Node.js: Modules § Loading from `node_modules` folders](https://nodejs.org/api/modules.html#loading-from-node_modules-folders)). Python has one search path for the whole process, set at startup; where the importing file sits plays no part. So the same `import` can pass or fail depending only on the folder and the command that started the process.

### Rules

**`-m` still depends on the current folder.** `-m` puts the current directory first, not the project. From another folder it no longer holds `pkg/`:

```
$ cd elsewhere && python -m pkg.b
Error while finding module specification for 'pkg.b' (ModuleNotFoundError: No module named 'pkg')
```

**Install the package to import it from anywhere.** Installing puts it on a later entry, `site-packages`, which is on the path from every folder. An *editable install* adds a `.pth` file there, a *path configuration file*, whose lines "are additional items (one per line) to be added to `sys.path`" at startup ([site § Site-specific configuration hook](https://docs.python.org/3.12/library/site.html#site-site-specific-configuration-hook)). With one, the package imports from any directory and still points at the source folder, so edits show without a reinstall ([uv: Locking and syncing § Editable installation](https://docs.astral.sh/uv/concepts/projects/sync/#editable-installation)).

**The first match wins, so the current folder can shadow a package.** Because the current directory comes before the standard library and `site-packages`, a local file with a module's name replaces it. In a folder holding a `json.py`:

```
$ python -c 'import json'
local json.py, not the standard library
$ python -P -c 'import json; print(json.__file__)'
/…/lib/python3.14/json/__init__.py
```

`-P`, added in 3.11, leaves that first entry out ([Command line § -P](https://docs.python.org/3.12/using/cmdline.html#cmdoption-P)).

**Guard a runnable module with `if __name__ == "__main__":`.** The same file is both run and imported: `python -c 'import pkg.b'` prints `__name__ = pkg.b`. Code under the guard runs only when the module is the top-level one, so a test can import the module without starting the program ([`__main__` § Idiomatic usage](https://docs.python.org/3.12/library/__main__.html#idiomatic-usage)).

## In this repo

Every CLI is started by module name, from whatever folder the user's session is in, so imports must come from the installed package, never from the current folder. The convention is one command shape for every hook and skill (`6c3f50b:skills/code-lessons/SKILL.md:L16`):

```
uv run -q --project "${CLAUDE_PLUGIN_ROOT}" python -m learning_curve.<module> <args>
```

### Map

| Piece | Code | Job |
|---|---|---|
| Build system | `6c3f50b:pyproject.toml:L9-11` | Makes uv install `learning_curve` as an editable package, so its `.pth` file exists. |
| `SessionEnd` hook | `6c3f50b:hooks/hooks.json:L8` | Runs `python -m learning_curve.course session-end` from the user's session folder. |
| Skill commands | `6c3f50b:skills/code-lessons/SKILL.md:L16` | Every skill calls a module the same way. |
| Main guard | `6c3f50b:learning_curve/course.py:L272-273` | Runs `main` only when the module is started, not when a test imports it. |

### Traced flow: the `SessionEnd` hook on a user's machine

1. **Start.** A session ends in the user's project, say `~/code/shop`. Claude Code runs the hook command from there (`6c3f50b:hooks/hooks.json:L8`), and `uv run --project` picks the plugin's environment.
2. **Build the path.** `python -m` puts `~/code/shop` first, which holds no `learning_curve`. At startup `site` reads `_editable_impl_learning_curve.pth` in the plugin's `site-packages`; its one line is the plugin folder.
3. **Search.** `import learning_curve` misses the first entry and finds the package through the `.pth` entry.
4. **Run.** `learning_curve.course` runs as `__main__`, so the guard calls `main`, which handles `session-end` (`6c3f50b:learning_curve/course.py:L272-273`).

Step 2's `.pth` file is [ADR 0034](../../decisions/0034-add-a-build-system-instead-of-the-pythonpath-prefix.md), superseding [ADR 0017](../../decisions/0017-pythonpath-prefix-instead-of-a-build-system.md). The problem: without a build system the package was not installed, so step 3 found nothing. The options: repeat a `PYTHONPATH` prefix in every hook and skill command, or add `[build-system]` so the package is installed. The choice: the build system, at the cost of a packaging section to maintain.

Notes: [`python -m` imports from the current directory](../../concepts/python-m-imports-from-the-current-directory.md), [`uv run --project` needs the package importable](../../concepts/uv-run-project-needs-the-package-importable.md), [The editor resolves imports from the interpreter it is pointed at](../../concepts/the-editor-resolves-imports-from-the-interpreter-it-is-point.md)

## Footnotes

- A test of the hook passed only because it ran from the repo folder: step 2's first entry held `learning_curve`, so the import worked without the install. Run import tests from a neutral folder, such as `tmp_path`.

## Sources

- [The initialization of the `sys.path` module search path](https://docs.python.org/3.12/library/sys_path_init.html#sys-path-init), accessed 2026-12-27
- [`__main__` § `__name__ == '__main__'`](https://docs.python.org/3.12/library/__main__.html#name-main), accessed 2026-12-27
- [Command line § -m](https://docs.python.org/3.12/using/cmdline.html#cmdoption-m), accessed 2026-12-27
- [Node.js: Modules § Loading from `node_modules` folders](https://nodejs.org/api/modules.html#loading-from-node_modules-folders), accessed 2026-12-27
- [site § Site-specific configuration hook](https://docs.python.org/3.12/library/site.html#site-site-specific-configuration-hook), accessed 2026-12-27
- [uv: Locking and syncing § Editable installation](https://docs.astral.sh/uv/concepts/projects/sync/#editable-installation), accessed 2026-12-27
- [Command line § -P](https://docs.python.org/3.12/using/cmdline.html#cmdoption-P), accessed 2026-12-27
- [`__main__` § Idiomatic usage](https://docs.python.org/3.12/library/__main__.html#idiomatic-usage), accessed 2026-12-27
