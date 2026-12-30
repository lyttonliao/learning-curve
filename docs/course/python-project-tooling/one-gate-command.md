# One gate command

## The concept

A developer runs the tests, an agent runs mypy, a reviewer runs nothing, and each calls the change done. "It passed" means something only when everyone ran the same checks.

### What a gate is

A *gate* is one command that runs every check a change must pass and fails if any of them fails. It is a shell line whose steps are joined by `&&`: the shell runs each step only if the one before it exited 0, and the line's exit status is that of the last step it ran ([Bash Reference Manual § Lists of Commands](https://www.gnu.org/software/bash/manual/html_node/Lists.html#Lists)). Its steps run in four stages:

1. **Fix.** Tools that rewrite files, such as a formatter, bring the code to its required layout.
2. **Check, fast.** Static checks read the code without running it: a linter, then a type checker. They are usually much faster than the tests.
3. **Test.** The test suite runs the code.
4. **Report.** The line exits 0 only if every step did; otherwise it stops at the first failing step and exits with that step's status.

What holds afterwards: exit 0 means every check passed on the files as they are now. On a clean scratch file, with the ruff and mypy settings from [ruff](ruff.md) and [mypy strict](mypy-strict.md), and an `echo` standing in for `pytest`:

```
$ ruff format g.py && ruff check g.py && mypy g.py && echo "tests ran"; echo "exit $?"
1 file left unchanged
All checks passed!
Success: no issues found in 1 source file
tests ran
exit 0
```

On `r.py` from [ruff](ruff.md), the same line stops at the linter:

```
$ ruff format r.py && ruff check --output-format concise r.py && mypy r.py && echo "tests ran"; echo "exit $?"
1 file reformatted
r.py:1:8: F401 [*] `os` imported but unused
r.py:5:15: UP045 [*] Use `X | None` for type annotations
r.py:5:35: B006 Do not use mutable data structures for argument defaults
Found 3 errors.
[*] 2 fixable with `--fix` (1 unsafe fix available with `--fix --unsafe-fixes`).
exit 1
```

mypy and the tests never started. The output holds one step's problems, and the 1 tells a script or an agent to stop.

**What `;` does not do.** Steps joined by `;` run one after another regardless, and the status is still the last one's ([§ Lists of Commands](https://www.gnu.org/software/bash/manual/html_node/Lists.html#Lists)). The same four steps on `r.py`, joined by `;`, printed the three lint findings and two mypy errors, then `tests ran`, and exited 0. A CI job or an agent reading that status sees a pass.

### Rules

**Everyone runs the same line.** A developer, a CI job and an agent then mean the same thing by "passed". The mypy docs give that advice for type checking: the same version, the same config, the same files, run in CI ([Using mypy with an existing codebase § Run mypy consistently and prevent regressions](https://mypy.readthedocs.io/en/stable/existing_code.html#run-mypy-consistently-and-prevent-regressions)). A gate extends it to every check, and running each tool through the project's lock file pins its version too (see [`uv` and lock files](uv-and-lock-files.md)).

**Order the steps fixing, then fast, then slow.** The formatter goes first, so the linter never reports what it would fix. The static checks go next, the tests last, so a typo fails in a fraction of a second, not after the suite. In this repo, with warm caches, including `uv run`: `ruff check` 0.02 s, `mypy` 0.16 s, `pytest` 1.85 s.

**A fixing step writes, so a passing gate can leave a diff.** `ruff format` rewrites files on disk and exits 0, so the change to commit includes its rewrite. Where nothing may change the files, such as CI, `ruff format --check` reports instead and fails:

```
$ ruff format --check r.py; echo "exit $?"
unformatted: File would be reformatted
...
1 file would be reformatted
exit 1
```

## In this repo

The gate is how every commit here is called done, by the developer and by an agent alike. It is one line in the README (`6c3f50b:README.md:L56`):

```
uv run ruff format learning_curve tests && uv run ruff check && uv run mypy learning_curve tests && uv run pytest -q
```

### Map

| Step | Stage | Fails on |
|---|---|---|
| `ruff format learning_curve tests` | Fix | Almost never; it rewrites |
| `ruff check` | Check, fast | `E F I UP B` findings (`6c3f50b:pyproject.toml:L23-24`) |
| `mypy learning_curve tests` | Check, fast | Strict type errors in code and tests (`6c3f50b:pyproject.toml:L26-28`) |
| `pytest -q` | Test | Any of 236 test cases (`6c3f50b:pyproject.toml:L30-31`) |

### Traced flow: a new required field on `Concept`

1. **Fix.** A field without a default is added to `Concept` (`6c3f50b:learning_curve/models.py:L170-184`). `ruff format` leaves the class as is or reflows it.
2. **Check, fast.** `ruff check` passes. `mypy` passes: the field is annotated, and no test constructs `Concept(...)` directly; they validate dicts.
3. **Test.** `pytest` fails: `CONCEPT_GOOD` (`6c3f50b:tests/test_models.py:L214`), the payload `tests/test_notes.py` also imports (`6c3f50b:tests/test_notes.py:L11`), lacks the field, and a missing required field is a validation error.
4. **Report.** The line exits non-zero, so the change is not done until the payloads are updated and the gate passes end to end.

Every `uv run` uses the locked tool versions, so the gate runs the same tools on any machine. The interpreter is not pinned, only `>=3.12`.

Notes: [A test count that drops more than expected means an edit deleted tests](../../concepts/a-test-count-that-drops-more-than-expected-means-an-edit-del.md), [Read `$?` before running anything else](../../concepts/read-before-running-anything-else.md)

## Footnotes

- The repo has no CI workflow; the gate runs locally before each commit. DESIGN plans GitHub Actions for the eval harness (`6c3f50b:DESIGN.md:L179`).

## Sources

- [Bash Reference Manual § Lists of Commands](https://www.gnu.org/software/bash/manual/html_node/Lists.html#Lists), accessed 2026-12-27
- [Using mypy with an existing codebase § Run mypy consistently and prevent regressions](https://mypy.readthedocs.io/en/stable/existing_code.html#run-mypy-consistently-and-prevent-regressions), accessed 2026-12-27
