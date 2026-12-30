# Module responsibilities

## The concept

In a codebase where any module may import any other, a change to one file can break a file that looks unrelated, and no file can be read or tested without loading the rest. Software left alone drifts that way, toward what is called a big ball of mud ([Architecture Patterns with Python § Why do our designs go wrong?](https://www.cosmicpython.com/book/introduction.html#_why_do_our_designs_go_wrong)).

### What module responsibilities are

A module's responsibility is the one question it answers: "what is a valid record?", "how is a note rendered?", "how is this command's input read?". Its imports are what it needs to answer that question. Together the imports form a dependency graph, and a layered design adds a rule about which way the edges may point ([Architecture Patterns with Python § Layering](https://www.cosmicpython.com/book/introduction.html#_layering)). It is built in three stages:

1. **Assign.** Give each module one responsibility, named in its docstring. A module that needs "and" to describe it holds two.
2. **Point.** Draw the imports and make them run one way: entry points import the logic, the logic imports the core, and the core imports nothing from the package. The Dependency Rule states it for any layering: "source code dependencies can only point inwards", so an inner module never names anything in an outer one ([The Clean Architecture § The Dependency Rule](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html#the-dependency-rule)). A **leaf module** is one that imports nothing else from its own package; the core of a one-way graph is made of leaves.
3. **Load.** At run time Python executes the graph. On first import, a module object is placed in `sys.modules` before its code runs, and its code then runs top to bottom ([The import system § Loading](https://docs.python.org/3.12/reference/import.html#loading)). A one-way graph loads cleanly in any order; a cycle meets a half-run module.

A package where the shared helper sits in the wrong module. `cli.py` defines `fail` and imports `state`; `state.py` needs `fail`:

```
# app/cli.py
from app.state import pending

def fail(errors):
    print({"errors": errors})
    return 1

# app/state.py
from app.cli import fail

def pending():
    return []
```

```
$ python -c "import app.cli"
  File "/…/app/cli.py", line 1, in <module>
    from app.state import pending
  File "/…/app/state.py", line 1, in <module>
    from app.cli import fail
ImportError: cannot import name 'fail' from partially initialized module 'app.cli' (most likely due to a circular import) (/…/app/cli.py)
```

`app.cli` was already in `sys.modules` when `state.py` asked for it, but its first line had not finished, so `fail` did not exist yet. The fix is not a cleverer import: `fail` answers "what does an error look like?", a question neither module owns. It moves to a leaf, `app/errors.py`, and both import from there:

```
# app/errors.py
def fail(errors):
    print({"errors": errors})
    return 1

# app/cli.py
from app.errors import fail
from app.state import pending

# app/state.py
from app.errors import fail
```

```
$ python -c "import app.cli; print('ok')"
ok
```

**What a folder layout does not do.** Folders such as `domain/`, `adapters/` and `entrypoints/` group files by kind, and show where each kind lives ([Architecture Patterns with Python § Putting things in folders](https://www.cosmicpython.com/book/chapter_04_service_layer.html#_putting_things_in_folders_to_see_where_it_all_belongs)). Python does not enforce them: nothing stops a file in `domain/` from importing one in `entrypoints/`. The direction of imports is a rule the code keeps, not one the layout gives you.

### Rules

**Dependencies point toward what changes least.** The core (the data shapes and their rules) changes when the problem changes; entry points change when a flag, a route or a framework changes. The innermost layer is the least likely to change when something external changes ([The Clean Architecture § Entities](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html#entities)). When the core imports nothing outward, a new flag never touches it, and a core rule can be tested with no files, network or CLI.

**A helper two modules need goes below both.** If the helper lives in one of them, the other must import it, and once the first also imports the second, the graph has a cycle. The example shows the fix: a new leaf both import. The Python FAQ lists restructuring the code so the recursive import is not needed as one of its remedies ([Programming FAQ § How can I have modules that mutually import each other?](https://docs.python.org/3.12/faq/programming.html#how-can-i-have-modules-that-mutually-import-each-other)).

**The traceback names a line, not the cause.** Import `app.state` first and the same cycle fails on the other name: `ImportError: cannot import name 'pending' from partially initialized module 'app.state'`. The failing line moves with import order; the cause is the pair of edges between the two modules, and the fix is in the graph, not at the line.

**`import x` instead of `from x import y` hides a cycle; it does not remove it.** With `import app.cli` in `state.py` and `app.cli.fail(...)` inside `pending`, the cyclic package loads, because the attribute is read only when `pending` runs. The FAQ lists this workaround too ([Programming FAQ § How can I have modules that mutually import each other?](https://docs.python.org/3.12/faq/programming.html#how-can-i-have-modules-that-mutually-import-each-other)). The two modules still cannot be read or tested apart, and any module-level use of the name fails again.

**A leaf's import cost is the leaf alone.** After the fix, importing the leaf loads nothing else from the package:

```
$ python -c "import sys, app.errors; print(sorted(m for m in sys.modules if m.startswith('app')))"
['app', 'app.errors']
```

This is what makes the core cheap to test and safe to import from anywhere.

## In this repo

learning-curve is one package, `learning_curve/`, of eleven modules. Its convention is that the models are a leaf and the commands sit on top: `models.py` imports nothing from the package (`6c3f50b:learning_curve/models.py:L3-7`), so every field rule and citation check is testable with no files, git or CLI.

### Map

Each module imports only modules above it in the table.

| Layer | Module | Owns | Imports from `learning_curve` |
|---|---|---|---|
| Leaves | `errors.py` | The JSON error shape every CLI prints: `fail` and `Errors` (`6c3f50b:learning_curve/errors.py:L1-13`) | none |
| Leaves | `models.py` | Every field rule and citation check | none |
| Leaves | `text.py` | Slugs and YAML-safe strings | none |
| Sources | `transcript.py` | The session digest, line-numbered | `errors` |
| Render | `concept.py` | Render, read back and plan notes | `models`, `text` |
| State | `course.py` | `.course/`: queue, transcript copies, picks, the hook | `concept`, `errors`, `models` |
| CLI helpers | `cli.py` | Load and validate a payload; transcript context | `course`, `errors`, `transcript` |
| Sources | `code.py` | The repo at a commit; code-ref context, checks and drift | `concept`, `errors`, `models` |
| Commands | `validate.py` | Check a decision | `cli`, `code`, `errors`, `models` |
| Commands | `notes.py` | Check and write notes | `cli`, `code`, `concept`, `errors`, `models` |
| Commands | `adr.py` | Write a decision | `cli`, `errors`, `models`, `text`, `validate` |

`transcript.py`, `course.py` and `code.py` each also have a `main`, so they are commands as well as libraries; their `main` sits on top of the module, and nothing imports it.

### Traced flow: `adr`, top to bottom

1. **Point: the entry point.** `adr.main` parses arguments (`6c3f50b:learning_curve/adr.py:L99-103`) and calls `validate.load_decision` (`6c3f50b:learning_curve/adr.py:L105-108`): writing reuses the check command's loader rather than repeating it.
2. **Point: one layer down.** `load_decision` merges `code.code_context` and `cli.session_markers` into one validation context (`6c3f50b:learning_curve/validate.py:L24`).
3. **Point: the leaf.** It passes a `TypeAdapter(Decision)` from `models` to `cli.load`, which validates (`6c3f50b:learning_curve/validate.py:L25`).
4. **Point: back up, through another leaf.** `adr.write_adr` names the file with `text.slugify` and creates it with `'x'` (`6c3f50b:learning_curve/adr.py:L85-89`); a failure is printed with `errors.fail` (`6c3f50b:learning_curve/adr.py:L110-113`).

Each step calls down. Nothing below `adr` knows it exists.

### Decisions that moved a helper down

- **Shared CLI helpers in `cli.py`** ([ADR 0011](../../decisions/0011-shared-cli-helpers-in-learning-curve-cli-py.md)). The ADR CLI needed the same fail and load block as `validate`. Importing a private helper across modules and copying it were rejected for one module both import.
- **`slugify` and `yaml_str` to `text.py`.** They began in `adr.py`, so the note renderer imported the ADR CLI; commit `d79481d` moved them "so concept no longer imports the ADR CLI".
- **`fail` and `Errors` to `errors.py`** ([ADR 0098](../../decisions/0098-every-cli-main-returns-an-exit-code-course-included.md)). Once `course` and `transcript` returned exit codes with JSON errors, they needed `fail`, which lived in `cli`; but `cli` imports both of them (`6c3f50b:learning_curve/cli.py:L10-12`). The ADR moves `fail` to a leaf "to break the import cycle", the example above at repo scale.

Notes: [A leaf module breaks an import cycle](../../concepts/a-leaf-module-breaks-an-import-cycle.md), [A dependency points from the step that builds to the step it builds on](../../concepts/a-dependency-points-from-the-step-that-builds-to-the-step-it.md)

## Footnotes

- `cli.py` imports `course` for one function, `transcript_path` (`6c3f50b:learning_curve/cli.py:L10`): the path rule for transcript copies, which `course.session_end` uses when it writes them (`6c3f50b:learning_curve/course.py:L206`).
- `code.py` imports `concept` for `read_front` (`6c3f50b:learning_curve/code.py:L14`), used only by `drift` to read a note's sources.

## Sources

- [Architecture Patterns with Python, Introduction § Why do our designs go wrong?](https://www.cosmicpython.com/book/introduction.html#_why_do_our_designs_go_wrong), accessed 2026-12-27
- [Architecture Patterns with Python, Introduction § Layering](https://www.cosmicpython.com/book/introduction.html#_layering), accessed 2026-12-27
- [Architecture Patterns with Python, ch. 4 § Putting things in folders to see where it all belongs](https://www.cosmicpython.com/book/chapter_04_service_layer.html#_putting_things_in_folders_to_see_where_it_all_belongs), accessed 2026-12-27
- [The Clean Architecture § The Dependency Rule](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html#the-dependency-rule), accessed 2026-12-27
- [The Clean Architecture § Entities](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html#entities), accessed 2026-12-27
- [The import system § Loading](https://docs.python.org/3.12/reference/import.html#loading), accessed 2026-12-27
- [Programming FAQ § How can I have modules that mutually import each other?](https://docs.python.org/3.12/faq/programming.html#how-can-i-have-modules-that-mutually-import-each-other), accessed 2026-12-27
