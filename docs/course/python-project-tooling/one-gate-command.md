# One gate command

## The concept

A gate is the check a change must pass before it counts as done. Making it **one command** matters more than which tools it runs: a developer, a CI job and an AI agent all run the same thing, so "it passed" means the same to each. The mypy docs make the point for type checking: run it the same way everywhere, with a script or an existing test tool, and in CI ([Using mypy with an existing codebase § Run mypy consistently and prevent regressions](https://mypy.readthedocs.io/en/stable/existing_code.html#run-mypy-consistently-and-prevent-regressions)). A gate extends that to every check.

Order matters. Cheap, fixing steps first: a formatter rewrites code, so the linter after it never reports what formatting would fix. Then the fast static checks. The slowest, the tests, last. `&&` between steps stops at the first failure, so the output is one problem, not five.

A gate is only as strong as its use. It works when "done" means "the gate passed", for people and for agents.

## In this repo

### Map

The gate is one line in the README (`cad193a:README.md:L47`):

```
uv run ruff format learning_curve tests && uv run ruff check && uv run mypy learning_curve tests && uv run pytest -q
```

| Step | Fixes or checks | Fails on |
|---|---|---|
| `ruff format` | Rewrites style | Almost never; it fixes |
| `ruff check` | Lint rules `E F I UP B` | Unused import, unsorted imports, likely bug |
| `mypy` | Strict types, code and tests | Missing annotation, wrong type |
| `pytest -q` | 200 test cases | Behavior |

### Traced flow: a change to a model

1. A new field is added to `Concept` without a default.
2. `ruff format` leaves the class as is or reflows it; `ruff check` passes.
3. `mypy` passes: the field is annotated.
4. `pytest` fails: payloads in `tests/test_models.py` and `tests/test_notes.py` lack the field, and a missing required field is a validation error.
5. The change is not done until the fixtures are updated and the gate passes end to end.

Every `uv run` uses the locked tool versions (see [`uv` and lock files](uv-and-lock-files.md)), so the gate runs the same tool versions on any machine. The Python interpreter is not pinned, only `>=3.12`, and mypy checks against the one running.

## Footnotes

- The repo has no CI workflow; the gate runs locally before each commit. DESIGN plans GitHub Actions for the eval harness (`cad193a:DESIGN.md:L179`).

## Sources

- [Using mypy with an existing codebase § Run mypy consistently and prevent regressions](https://mypy.readthedocs.io/en/stable/existing_code.html#run-mypy-consistently-and-prevent-regressions), accessed 2026-12-18
