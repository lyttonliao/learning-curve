# mypy strict

## The concept

mypy checks type hints statically, without running the code. By default it skips functions without annotations, so a codebase can be partly typed. `--strict` "enables a defined subset of optional error-checking flags", mostly "checks for inadvertent type unsoundness", including `--disallow-untyped-defs` and `--disallow-any-generics` ([The mypy command line § --strict](https://mypy.readthedocs.io/en/stable/command_line.html#cmdoption-mypy-strict)). Under strict, every function needs annotations and `list` without a type argument is an error. The exact flag list can change between mypy versions.

Libraries with runtime magic need help. Pydantic builds `__init__` from field annotations at run time. Plain mypy synthesizes that `__init__` but types it strictly: it reports errors on calls Pydantic would accept by converting the input, and it misses an unannotated field. Pydantic's docs show this with `Model(age=42, list_of_ints=[1, '2', b'3'])`. Pydantic's mypy plugin teaches mypy the generated signatures ([Pydantic: Mypy](https://docs.pydantic.dev/latest/integrations/mypy/#_top)).

Type checking pays off when it is consistent: the mypy docs advise everyone run the same mypy version with the same config on the same files, and run it in CI ([Using mypy with an existing codebase § Run mypy consistently and prevent regressions](https://mypy.readthedocs.io/en/stable/existing_code.html#run-mypy-consistently-and-prevent-regressions)).

## In this repo

### Map

| Setting | Code | Effect |
|---|---|---|
| `strict = true` | `cad193a:pyproject.toml:L26-27` | Every function annotated, no bare generics. |
| Pydantic plugin | `cad193a:pyproject.toml:L28` | mypy sees model constructors and field types. |
| Checked paths | `cad193a:README.md:L47` | `learning_curve` and `tests`: the tests are typed too. |

### Traced flow: what strict pins in this codebase

1. **Generic CLI loader.** `load` is generic over the adapter's type (`cad193a:learning_curve/cli.py:L32`):

   ```
   def load[T](adapter: TypeAdapter[T], file: str | None, context: dict[str, Any] | None = None) -> T:
   ```

   `load(TypeAdapter(list[Concept]), ...)` returns `list[Concept]`, so `notes` gets typed concepts without a cast.

2. **Tests are checked.** Every fixture parameter is annotated: `capsys: pytest.CaptureFixture[str]`, `monkeypatch: pytest.MonkeyPatch` (`cad193a:tests/test_validate.py:L37-39`). A test that passes the wrong type to a helper fails the gate before it runs.

3. **Validation context is untyped.** Pydantic types `info.context` as `Any | None`, so the validators read it through `.get()` and handle `None` (`cad193a:learning_curve/models.py:L90-92`). Strict mode cannot see into it; the tests of each validator cover it instead.

The type-checker is part of "done", not an optional extra; see [One gate command](one-gate-command.md).

## Footnotes

- `load[T]` uses the Python 3.12 type parameter syntax (PEP 695), so the floor cannot drop below 3.12.
- The lock pins mypy 2.4.1; the cited docs are for 2.5.0.

## Sources

- [The mypy command line § --strict](https://mypy.readthedocs.io/en/stable/command_line.html#cmdoption-mypy-strict), accessed 2026-12-18
- [Pydantic: Mypy](https://docs.pydantic.dev/latest/integrations/mypy/#_top), accessed 2026-12-18
- [Using mypy with an existing codebase § Run mypy consistently and prevent regressions](https://mypy.readthedocs.io/en/stable/existing_code.html#run-mypy-consistently-and-prevent-regressions), accessed 2026-12-18
