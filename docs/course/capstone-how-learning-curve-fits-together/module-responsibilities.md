# Module responsibilities

## The concept

A module's responsibility is the one question it answers; its imports say what it needs to answer it. When imports run one way, from entry points down to the models, a module can be read, tested and changed knowing only what is below it.

Python enforces less than it seems. On import, a module is placed in `sys.modules` "before the loader executes the module code" ([The import system § Loading](https://docs.python.org/3.12/reference/import.html#loading)). If two modules import each other, the second gets the first while it is still half-run: names defined below its import line do not exist yet, and the import fails with an `ImportError` (or an `AttributeError`) at the import line. CPython's message hints at a circular import, but not at which design choice caused it. A one-way import graph rules this out.

## In this repo

### Map

| Layer | Module | Owns | Imports from `learning_curve` |
|---|---|---|---|
| Models | `models.py` | Every field rule and citation check | none |
| Helpers | `text.py` | Slugs and YAML-safe strings | none |
| Sources | `transcript.py` | The session digest, line-numbered | none |
| Render | `concept.py` | Render, read back and plan notes | `models`, `text` |
| State | `course.py` | `.course/`: queue, transcript copies, picks, the hook | `concept`, `models` |
| CLI helpers | `cli.py` | Load and validate a payload; JSON errors; transcript context | `course`, `transcript` |
| Sources + command | `code.py` | The repo at a commit; code-ref context and check | `cli`, `models` |
| Commands | `validate.py` | Check a decision | `cli`, `code`, `models` |
| Commands | `notes.py` | Check and write notes | `cli`, `code`, `concept`, `models` |
| Commands | `adr.py` | Write a decision | `cli`, `models`, `text`, `validate` |

Imports run up the table only. `models.py` imports nothing from the package (`ca471b1:learning_curve/models.py:L3-7`), so every rule is testable with no files, git or CLI.

### Traced flow: `adr`, top to bottom

1. `adr.main` parses arguments (`ca471b1:learning_curve/adr.py:L98-102`) and calls `validate.load_decision` (`ca471b1:learning_curve/adr.py:L104-107`): writing reuses the check command's loader rather than repeating it.
2. `load_decision` merges `code.code_context` and `cli.session_markers` and calls `cli.load` (`ca471b1:learning_curve/validate.py:L23-24`).
3. `load_decision` passes a `TypeAdapter(Decision)` from `models` to `cli.load`, which validates (`ca471b1:learning_curve/validate.py:L24`).
4. `adr.write_adr` renders with `text.slugify` and writes with `'x'` (`ca471b1:learning_curve/adr.py:L81-89`).

Each step calls down. Nothing below `adr` knows it exists.

Decision: **shared CLI helpers in `cli.py`** ([ADR 0011](../../decisions/0011-shared-cli-helpers-in-learning-curve-cli-py.md)). The ADR CLI needed the same fail and load block as `validate`; importing a private helper across modules or copying it were rejected for one module both import.

## Footnotes

- `cli.py` imports `course` for `transcript_path` (`ca471b1:learning_curve/cli.py:L11`), a CLI helper depending on the state module. It is one function, the path rule for transcript copies; `course.session_end` uses the same function when it writes them. `code.py` likewise imports `cli` for `fail`, because it is also a command with its own `main`.

## Sources

- [The import system § Loading](https://docs.python.org/3.12/reference/import.html#loading), accessed 2026-12-18
