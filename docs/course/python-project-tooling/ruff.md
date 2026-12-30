# ruff

## The concept

Review time goes to layout and to small slips a reader skims past: an import left unused after an edit, a list shared by every call. A tool that reads the code catches them on every change, the same way each time, without running anything.

### What a formatter and a linter are

*Static analysis* reads source code without running it. Ruff is two such tools in one, a formatter and a linter, used in three stages:

1. **Format.** `ruff format` discards the file's layout and prints the tree again in one style, Black's ([The Ruff Formatter § Philosophy](https://docs.astral.sh/ruff/formatter/#philosophy)). It changes layout, never meaning, and writes the result back to the file.
2. **Lint.** `ruff check` matches the tree against a set of *rules* and reports each match as a finding: file, line, column, rule code, message. A rule code starts with a prefix that names the tool the rule came from, `F` for Pyflakes, `E` for pycodestyle ([The Ruff Linter § Rule selection](https://docs.astral.sh/ruff/linter/#rule-selection)). It exits 0 with no findings and 1 with any ([§ Exit codes](https://docs.astral.sh/ruff/linter/#exit-codes)).
3. **Fix.** Some rules carry an automatic fix; `ruff check --fix` applies them and reports what is left.

Configuration lives in `pyproject.toml`: `line-length` under `[tool.ruff]`, the rule list as `select` under `[tool.ruff.lint]`. In a scratch folder with `select = ["E", "F", "I", "UP", "B"]` and a line length of 100 (here and below, commands run inside a project environment, `uv run` left out), a clean file passes:

```
$ ruff check ok.py; echo "exit $?"
All checks passed!
exit 0
```

`r.py` has an unused import, an `Optional` annotation, a list default, and two statements on one long line:

```
$ ruff check --output-format concise r.py; echo "exit $?"
r.py:1:8: F401 [*] `os` imported but unused
r.py:5:15: UP045 [*] Use `X | None` for type annotations
r.py:5:35: B006 Do not use mutable data structures for argument defaults
r.py:6:22: E702 Multiple statements on one line (semicolon)
r.py:6:101: E501 Line too long (111 > 100)
Found 5 errors.
[*] 2 fixable with `--fix` (1 unsafe fix available with `--fix --unsafe-fixes`).
exit 1
```

**What a type checker does that a linter does not.** "Ruff is a linter, not a type checker" ([Ruff FAQ § How does Ruff compare to ty, Mypy, Pyright or Pyre?](https://docs.astral.sh/ruff/faq/#how-does-ruff-compare-to-ty-mypy-pyright-or-pyre)): it matches patterns in one file and does not follow types. A function annotated `-> str` that returns its `int` argument passes `ruff check` with `All checks passed!`; mypy reports `Incompatible return value type (got "int", expected "str")`. The FAQ also gives the reverse: a type checker does not report an unused import. A project runs both; [mypy strict](mypy-strict.md) is the other half.

### Rules

**Run the formatter before the linter.** Layout findings disappear once the formatter has run, so linting first reports work the next step does for free. On `r.py`:

```
$ ruff format r.py && ruff check --output-format concise r.py
1 file reformatted
r.py:1:8: F401 [*] `os` imported but unused
r.py:5:15: UP045 [*] Use `X | None` for type annotations
r.py:5:35: B006 Do not use mutable data structures for argument defaults
Found 3 errors.
```

The formatter split the line, clearing `E702` and `E501`; the other three are about what the code does, which it never changes. It only wraps what it can: a long string literal stays long and still trips `E501` ([§ Conflicting lint rules](https://docs.astral.sh/ruff/formatter/#conflicting-lint-rules)).

**Select a short list of rule families on purpose.** A prefix turns on every rule under it: `select = ["E", "F"]` is all of pycodestyle's errors and all of Pyflakes. Ruff advises starting there and adding one group at a time, and warns that `ALL` "will implicitly enable new rules whenever you upgrade" ([§ Rule selection](https://docs.astral.sh/ruff/linter/#rule-selection)). Every finding from a deliberate list is worth fixing; findings from a noisy one get ignored.

**`--fix` applies only safe fixes.** A safe fix keeps what the code does; an unsafe fix "could lead to a change in runtime behavior" ([§ Fix safety](https://docs.astral.sh/ruff/linter/#fix-safety)). On the formatted `r.py`:

```
$ ruff check --fix --output-format concise r.py
r.py:3:32: B006 Do not use mutable data structures for argument defaults
Found 4 errors (3 fixed, 1 remaining).
1 unsafe fix available with `--fix --unsafe-fixes`.
```

Removing the unused import and rewriting `Optional[str]` keep behavior. Replacing `seen=[]` changes what callers see, so Ruff leaves it to a person.

**Silence one finding on its line, by code.** `# noqa: F401` at the end of a line ignores that rule there, and a bare `# noqa` ignores every rule on the line ([§ Line-level](https://docs.astral.sh/ruff/linter/#line-level)). `import os  # noqa: F401` passes; naming the code keeps other findings on that line visible.

## In this repo

Ruff formats and lints the package and its tests as the first two steps of the gate. The one repo-wide setting: five rule families, `E`, `F`, `I`, `UP` and `B`, with a 100-character line (`6c3f50b:pyproject.toml:L20-24`):

```
[tool.ruff.lint]
select = ["E", "F", "I", "UP", "B"] # errors, pyflakes, import sort, pyupgrade, bugbear
```

### Map

| Piece | Code | Job |
|---|---|---|
| `line-length = 100` | `6c3f50b:pyproject.toml:L20-21` | Formatter and `E501` wrap at 100. |
| `select` | `6c3f50b:pyproject.toml:L23-24` | `E` pycodestyle errors, `F` Pyflakes, `I` import sort, `UP` pyupgrade, `B` bugbear. |
| Gate steps | `6c3f50b:README.md:L56` | `ruff format learning_curve tests`, then `ruff check`, with no `--fix`. |

### Traced flow: what each stage leaves in the code

1. **Format.** `ruff format` runs first in the gate (`6c3f50b:README.md:L56`), so `ruff check` never reports layout the formatter fixes.
2. **Lint, `I`.** Imports sort into standard library, third party, then `learning_curve`, as every module's header shows (`6c3f50b:learning_curve/notes.py:L3-14`).
3. **Lint, `UP`.** Annotations use `X | None` over `Optional[X]` and `list[X]` over `List[X]`, as in the models (`6c3f50b:learning_curve/models.py:L53`, `6c3f50b:learning_curve/models.py:L180`).
4. **Lint, `B`.** A mutable default argument to a function is reported. Model fields are not function arguments; `Field(default_factory=list)` is Pydantic's own idiom (`6c3f50b:learning_curve/models.py:L180`).
5. **Fix.** The gate has no `--fix`: a finding stops it, and a person or agent applies the fix.

Notes: [Brackets continue a line; adjacent strings join](../../concepts/brackets-continue-a-line-adjacent-strings-join.md)

## Footnotes

- `line-length` was raised to 100 in one commit with a reformat of the tests (`9d8a0d5`).

## Sources

- [The Ruff Formatter § Philosophy](https://docs.astral.sh/ruff/formatter/#philosophy), accessed 2026-12-27
- [The Ruff Linter § Rule selection](https://docs.astral.sh/ruff/linter/#rule-selection), accessed 2026-12-27
- [The Ruff Linter § Exit codes](https://docs.astral.sh/ruff/linter/#exit-codes), accessed 2026-12-27
- [Ruff FAQ § How does Ruff compare to ty, Mypy, Pyright or Pyre?](https://docs.astral.sh/ruff/faq/#how-does-ruff-compare-to-ty-mypy-pyright-or-pyre), accessed 2026-12-27
- [The Ruff Formatter § Conflicting lint rules](https://docs.astral.sh/ruff/formatter/#conflicting-lint-rules), accessed 2026-12-27
- [The Ruff Linter § Fix safety](https://docs.astral.sh/ruff/linter/#fix-safety), accessed 2026-12-27
- [The Ruff Linter § Line-level](https://docs.astral.sh/ruff/linter/#line-level), accessed 2026-12-27
