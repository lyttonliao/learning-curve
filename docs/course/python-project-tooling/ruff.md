# ruff

## The concept

Review time goes to style and to small slips a reader skims past: an import left unused after an edit, a list shared by every call. A tool that reads the code catches them on every change, the same way each time.

Ruff parses each file once and runs two tools on the result. The formatter, `ruff format`, discards the file's layout and prints the code again in one style, Black's ([The Ruff Formatter § Philosophy](https://docs.astral.sh/ruff/formatter/#philosophy)); it changes layout and never meaning. The linter, `ruff check`, matches the code against rules and reports each match; a rule's code starts with a prefix that names the tool it came from, `F` for Pyflakes, `E` for pycodestyle ([The Ruff Linter § Rule selection](https://docs.astral.sh/ruff/linter/#rule-selection)). Some rules come with a fix. On a scratch file, with this repo's rule list (here and below, commands run inside the project environment, `uv run` left out):

```
$ ruff check --output-format concise r.py
r.py:1:8: F401 [*] `os` imported but unused
r.py:5:15: UP045 [*] Use `X | None` for type annotations
r.py:5:35: B006 Do not use mutable data structures for argument defaults
r.py:6:101: E501 Line too long (116 > 100)
$ ruff format r.py && ruff check --output-format concise r.py
1 file reformatted
r.py:1:8: F401 [*] `os` imported but unused
r.py:5:15: UP045 [*] Use `X | None` for type annotations
r.py:5:35: B006 Do not use mutable data structures for argument defaults
```

The formatter cleared the long line and nothing else. The other three findings are about what the code does, and the formatter does not change that.

**Format: run the formatter before the linter.** Layout findings such as `E501` disappear once the formatter has run, so linting first reports work the next step does for free. The formatter only tries to wrap: a long string literal stays long and still trips `E501` ([§ Conflicting lint rules](https://docs.astral.sh/ruff/formatter/#conflicting-lint-rules)).

**Rules: select a short list on purpose.** A prefix turns on every rule under it: `select = ["E", "F"]` is all of pycodestyle's errors and all of Pyflakes. Ruff advises starting there and adding one group at a time, and warns that `ALL` "will implicitly enable new rules whenever you upgrade" ([§ Rule selection](https://docs.astral.sh/ruff/linter/#rule-selection)). Every finding from a deliberate list is worth fixing; a finding from a noisy one gets ignored.

**Fixes: `--fix` applies only the safe ones.** A safe fix keeps what the code does; an unsafe fix "could lead to a change in runtime behavior" ([§ Fix safety](https://docs.astral.sh/ruff/linter/#fix-safety)). On the same file:

```
$ ruff check --fix --output-format concise r.py
r.py:3:32: B006 Do not use mutable data structures for argument defaults
Found 4 errors (3 fixed, 1 remaining).
1 unsafe fix available with `--fix --unsafe-fixes`.
```

Rewriting `Optional[str]` and removing the imports left unused keep behavior. Replacing `seen=[]` changes what callers see, so Ruff leaves it to a person.

This repo selects five families, `E`, `F`, `I`, `UP` and `B`, and its gate runs `ruff check` without `--fix` (`6c3f50b:pyproject.toml:L24`).

## In this repo

### Map

| Setting | Code | Effect |
|---|---|---|
| `line-length = 100` | `cad193a:pyproject.toml:L20-21` | Formatter and `E501` wrap at 100. |
| `select` | `cad193a:pyproject.toml:L23-24` | `E` errors, `F` Pyflakes, `I` import sort, `UP` pyupgrade, `B` bugbear. |

```
[tool.ruff.lint]
select = ["E", "F", "I", "UP", "B"] # errors, pyflakes, import sort, pyupgrade, bugbear
```

### Traced flow: what each family catches here

1. **`F`** catches the unused import left after a refactor.
2. **`I`** sorts imports into standard library, third party, then `learning_curve`, as every module's header shows (`cad193a:learning_curve/notes.py:L3-13`).
3. **`UP`** rewrites old syntax for the target Python: `X | None` over `Optional[X]`, `list[X]` over `List[X]`, which the models use throughout (`cad193a:learning_curve/models.py:L53`, `cad193a:learning_curve/models.py:L180`).
4. **`B`** catches likely bugs such as a mutable default argument to a function. It does not check model fields; the models' `Field(default_factory=list)` is Pydantic's own idiom (`cad193a:learning_curve/models.py:L180`).

The formatter runs first in the gate, so lint never reports what formatting fixes.

## Footnotes

- `line-length` was raised to 100 in one commit with a reformat of the tests (`9d8a0d5`).

## Sources

- [The Ruff Formatter § Philosophy](https://docs.astral.sh/ruff/formatter/#philosophy), accessed 2026-12-24
- [The Ruff Linter § Rule selection](https://docs.astral.sh/ruff/linter/#rule-selection), accessed 2026-12-24
- [The Ruff Formatter § Conflicting lint rules](https://docs.astral.sh/ruff/formatter/#conflicting-lint-rules), accessed 2026-12-24
- [The Ruff Linter § Fix safety](https://docs.astral.sh/ruff/linter/#fix-safety), accessed 2026-12-24
