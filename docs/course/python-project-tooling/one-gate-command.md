# One gate command

## The concept

A developer runs the tests, an agent runs mypy, a reviewer runs nothing, and each calls the change done. "It passed" means something only when everyone ran the same checks.

A gate is one command line whose steps are joined by `&&`. The shell runs each step only if the step before it exited 0 ([Bash Reference Manual § Lists of Commands](https://www.gnu.org/software/bash/manual/html_node/Lists.html#Lists)), and the line's exit status is that of the last step it ran. So the line succeeds only if every step did, and it stops at the first failure. On the scratch file from [ruff](ruff.md):

```
$ ruff format r.py && ruff check --output-format concise r.py && mypy --strict r.py && echo "tests ran"; echo "exit $?"
1 file reformatted
r.py:1:8: F401 [*] `os` imported but unused
r.py:5:15: UP045 [*] Use `X | None` for type annotations
r.py:5:35: B006 Do not use mutable data structures for argument defaults
Found 3 errors.
[*] 2 fixable with `--fix` (1 unsafe fix available with `--fix --unsafe-fixes`).
exit 1
```

mypy and the tests never started. The output holds one step's problems, and the 1 tells a script or an agent to stop.

**One line: everyone runs the same command.** A developer, a CI job and an agent then mean the same thing by "passed". The mypy docs give that advice for type checking: the same version, the same config, the same files, run in CI ([Using mypy with an existing codebase § Run mypy consistently and prevent regressions](https://mypy.readthedocs.io/en/stable/existing_code.html#run-mypy-consistently-and-prevent-regressions)). A gate extends it to every check.

**Stops at the first failure: order the steps fixing, then fast, then slow.** The formatter goes first, so the linter never reports what it would fix. The fast static checks go next, the tests last, so a typo fails in a fraction of a second, not after the suite. Here, with warm caches: `ruff check` 0.06 s, `mypy` 0.16 s, `pytest` 2.4 s.

**Fixing steps write: a passing gate can leave a diff.** `ruff format` rewrites files on disk and exits 0, so the change to commit includes its rewrite. Where nothing may change the files, such as CI, `ruff format --check` reports instead and fails:

```
$ ruff format --check r.py; echo "exit $?"
unformatted: File would be reformatted
...
1 file would be reformatted
exit 1
```

This repo's gate is the one line in the README that every commit must pass (`6c3f50b:README.md:L56`).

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

- [Bash Reference Manual § Lists of Commands](https://www.gnu.org/software/bash/manual/html_node/Lists.html#Lists), accessed 2026-12-24
- [Using mypy with an existing codebase § Run mypy consistently and prevent regressions](https://mypy.readthedocs.io/en/stable/existing_code.html#run-mypy-consistently-and-prevent-regressions), accessed 2026-12-24
