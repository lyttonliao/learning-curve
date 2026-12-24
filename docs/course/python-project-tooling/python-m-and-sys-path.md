# `python -m` and `sys.path`

## The concept

A command that imports the project works from the repo folder and fails with `ModuleNotFoundError` from any other. Nothing in the code changed; where Python looked for it did.

`import pkg` works only if Python finds `pkg` in one of the folders listed in `sys.path`, the *module search path*. Python builds that list at startup, and its first entry depends on how you started the program ([The initialization of the `sys.path` module search path](https://docs.python.org/3.12/library/sys_path_init.html#sys-path-init)):

- `python pkg/b.py` (a file): the first entry is the folder holding the script, `pkg/`;
- `python -m pkg.b` (a module name): the first entry is the current directory.

In a scratch folder holding the package `pkg/`, where `pkg/b.py` runs `from pkg import a`:

```
$ python -m pkg.b
sys.path[0] = /…/pm
imported 1
$ python pkg/b.py
sys.path[0] = /…/pm/pkg
ModuleNotFoundError: No module named 'pkg'
```

Run as a file, Python looks for `pkg` inside `pkg/` and misses it. Run with `-m`, it looks in the current folder, which holds `pkg/`. `-m` itself means: "search `sys.path` for the named module and execute its contents as the `__main__` module" ([Command line § -m](https://docs.python.org/3.12/using/cmdline.html#cmdoption-m)).

**First entry: `-m` still depends on the current folder.** From another folder, the current directory no longer holds `pkg/`:

```
$ cd elsewhere && python -m pkg.b
Error while finding module specification for 'pkg.b' (ModuleNotFoundError: No module named 'pkg')
```

**Later entries: install the package to import it from anywhere.** Installing puts it on `sys.path` for good. An *editable install* adds a `.pth` file to `site-packages`; a `.pth` file is a *path configuration file*, whose lines "are additional items (one per line) to be added to `sys.path`" at startup ([site § Site-specific configuration hook](https://docs.python.org/3.12/library/site.html#site-site-specific-configuration-hook)). In this repo's `.venv`, `_editable_impl_learning_curve.pth` holds one line, the repo folder, so from any directory:

```
$ uv run -q --project ~/work/learning-curve python -c 'import learning_curve; print(learning_curve.__file__)'
/…/learning-curve/learning_curve/__init__.py
```

This repo runs every command this way, by module name, inside the plugin's own environment (`6c3f50b:skills/code-lessons/SKILL.md:L16`):

```
uv run -q --project "${CLAUDE_PLUGIN_ROOT}" python -m learning_curve.<module> <args>
```

## In this repo

### Map

| Piece | Job |
|---|---|
| `[build-system]` with hatchling | Makes uv install `learning_curve` as an editable package, so the `.pth` file exists (`6c3f50b:pyproject.toml:L9-11`) |
| The `SessionEnd` hook | Runs `python -m learning_curve.course session-end` from the user's session folder (`6c3f50b:hooks/hooks.json:L8`) |
| Skill commands | Every skill calls a module the same way (`6c3f50b:skills/code-lessons/SKILL.md:L16`) |
| `if __name__ == "__main__":` | Each CLI module runs `main` only when started with `-m` or as a file, not when imported (`6c3f50b:learning_curve/course.py:L272-273`) |

### Traced flow: the `SessionEnd` hook on a user's machine

1. A session ends in the user's project, say `~/code/shop`. Claude Code runs the hook command from there (`6c3f50b:hooks/hooks.json:L8`).
2. `uv run --project "${CLAUDE_PLUGIN_ROOT}"` picks the plugin's environment, not the user's project.
3. `python -m learning_curve.course` starts with `sys.path[0]` = `~/code/shop`, which holds no `learning_curve`.
4. Python reaches `site-packages`, where the editable `.pth` file added the plugin folder, and imports `learning_curve` from there.
5. `course` runs as `__main__`, so its `main` handles `session-end` (`6c3f50b:learning_curve/course.py:L272-273`).

Step 4 is [ADR 0034](../../decisions/0034-add-a-build-system-instead-of-the-pythonpath-prefix.md), superseding [ADR 0017](../../decisions/0017-pythonpath-prefix-instead-of-a-build-system.md). The problem: without a build system the package was not installed, so step 4 found nothing. The options: repeat a `PYTHONPATH` prefix in every hook and skill command, or add `[build-system]` so the package is installed. The choice: the build system, at the cost of a packaging section to maintain.

## Footnotes

- A test of the hook passed only because it ran from the repo folder: step 3's `sys.path[0]` held `learning_curve`, so the import worked without the install. Run import tests from a neutral folder, such as `tmp_path`.
- Python 3.11 added `-P`, which drops that first entry, so the current folder can no longer shadow an installed module ([Command line § -P](https://docs.python.org/3.12/using/cmdline.html#cmdoption-P)).

## Sources

- [The initialization of the `sys.path` module search path](https://docs.python.org/3.12/library/sys_path_init.html#sys-path-init), accessed 2026-12-23
- [Command line § -m](https://docs.python.org/3.12/using/cmdline.html#cmdoption-m), accessed 2026-12-23
- [Command line § -P](https://docs.python.org/3.12/using/cmdline.html#cmdoption-P), accessed 2026-12-23
- [site § Site-specific configuration hook](https://docs.python.org/3.12/library/site.html#site-site-specific-configuration-hook), accessed 2026-12-23
