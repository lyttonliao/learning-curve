# ruff

## The concept

Ruff is two tools in one binary. `ruff format` is a code formatter, "designed as a drop-in replacement for Black" ([The Ruff Formatter](https://docs.astral.sh/ruff/formatter/#the-ruff-formatter)): it rewrites code to one style, so style never comes up in review. `ruff check` is a linter: it reports code that is legal but likely wrong or outdated.

Lint rules are chosen, not all on. `lint.select` takes rule codes or prefixes, where the prefix names the rule's source: `F` for Pyflakes, `E` for pycodestyle ([The Ruff Linter § Rule selection](https://docs.astral.sh/ruff/linter/#rule-selection)). `select = ["E", "F"]` turns on every rule from both. A short, deliberate list keeps every warning worth fixing; `ALL` turns on everything, and new rules arrive silently with each upgrade.

Example: Pyflakes' `F401` flags an unused import, the dead code left after an edit. Bugbear's `B006` flags a mutable default argument such as `def f(x=[])`, where every call shares one list.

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

- [The Ruff Formatter](https://docs.astral.sh/ruff/formatter/#the-ruff-formatter), accessed 2026-12-18
- [The Ruff Linter § Rule selection](https://docs.astral.sh/ruff/linter/#rule-selection), accessed 2026-12-18
