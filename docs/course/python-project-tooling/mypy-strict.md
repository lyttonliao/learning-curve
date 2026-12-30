# mypy strict

## The concept

A wrong type shows up only when the line that misuses it runs, and tests run some paths, not all. A type checker reads every path without running any of them.

### What a type checker does

mypy is a *static type checker*: it reads the annotations in the code and reports every operation that does not fit them, before the code runs. Four stages:

1. **Annotate.** You write types on function parameters and returns, and on variables where inference cannot tell. Annotations change nothing at run time.
2. **Infer.** mypy gives every expression a type, from the annotations and from what each operation returns. A value with no known type gets `Any`, which every operation accepts.
3. **Check.** mypy compares each call, return and operation against those types and reports each mismatch as `file:line: error: message [code]`. By default it "will not type check dynamically typed functions", that is, functions with no annotations at all ([mypy: Getting started § Dynamic vs static typing](https://mypy.readthedocs.io/en/stable/getting_started.html#dynamic-vs-static-typing)).
4. **Report.** mypy exits 0 with no errors and 1 with any, so a script can stop on it.

One annotated function, called correctly:

```
$ cat ok.py
def add(x: int) -> int:
    return x + 1


print(add(2))
$ mypy ok.py
Success: no issues found in 1 source file
```

`bad.py` prints `start`, then calls the same function with a string. It fails at the check stage, with the line and the reason:

```
$ mypy bad.py
bad.py:6: error: Argument 1 to "add" has incompatible type "str"; expected "int"  [arg-type]
Found 1 error in 1 file (checked 1 source file)
```

**What the interpreter does not do.** Python reads annotations and does not check them: "You can always use the Python interpreter to run your code, even if mypy reports errors" ([Welcome to mypy documentation](https://mypy.readthedocs.io/en/stable/index.html#welcome-to-mypy-documentation)). `python bad.py` prints `start` and runs until line 2, then fails with `TypeError: can only concatenate str (not "int") to str`, inside `add` rather than at the call. Nothing stops code mypy rejected from running, so the check has to be a step someone runs: [One gate command](one-gate-command.md). Neither tool checks data at run time; that is a validation library's job ([Models and types](../data-validation-with-pydantic/models-and-types.md)).

### Rules

**`--strict` makes every function annotated.** Two functions with the same kind of bug, one unannotated:

```
$ cat m.py
def total(prices):
    return sum(prices) + "tax"


def add(x: int) -> int:
    return x + "1"
$ mypy m.py
m.py:6: error: Unsupported operand types for + ("int" and "str")  [operator]
$ mypy --strict m.py
m.py:1: error: Function is missing a type annotation  [no-untyped-def]
m.py:6: error: Unsupported operand types for + ("int" and "str")  [operator]
```

Default mode skipped `total`. Strict turns on a set of flags, among them `--disallow-untyped-defs` ([The mypy command line § --strict](https://mypy.readthedocs.io/en/stable/command_line.html#cmdoption-mypy-strict)), and it flags the missing annotation, not the bug inside: the bug shows once `total` is annotated. The set of flags can change between mypy versions. On an existing untyped codebase, mypy suggests building up to strict one flag at a time ([§ Strict mode and configuration](https://mypy.readthedocs.io/en/stable/getting_started.html#strict-mode-and-configuration)).

**One `Any` turns off checking downstream.** Anything derived from an `Any` is `Any` too ([mypy: Dynamically typed code § Operations on Any values](https://mypy.readthedocs.io/en/stable/dynamic_typing.html#operations-on-any-values)). `json.loads` returns `Any`, so even strict mode passes the bad addition and catches only the return:

```
$ cat a.py
import json


def count(raw: str) -> int:
    data = json.loads(raw)
    return data["n"] + "x"
$ mypy --strict a.py
a.py:6: error: Returning Any from function declared to return "int"  [no-any-return]
```

Data read from outside, such as JSON, a file or an environment variable, needs a type where it enters: a model that validates it, or a `cast` the code can defend.

**Code a library builds at run time needs the library's plugin.** mypy sees only the code as written. Pydantic builds a model's `__init__` from its fields at run time and converts input, so `level="2"` becomes `2`. Without the plugin, mypy rejects a call Pydantic accepts. Both config files set `strict = True`; the second adds `plugins = pydantic.mypy`:

```
$ cat p.py
from pydantic import BaseModel


class Note(BaseModel):
    title: str
    level: int


Note(title="x", level="2")
Note(title="x")
$ mypy --config-file strict.ini p.py
p.py:9: error: Argument "level" to "Note" has incompatible type "str"; expected "int"  [arg-type]
p.py:10: error: Missing named argument "level" for "Note"  [call-arg]
$ mypy --config-file strict-plugin.ini p.py
p.py:10: error: Missing named argument "level" for "Note"  [call-arg]
```

The plugin writes the `__init__` signature for mypy, typing each field as `Any` in it unless `init_typed` is set, because Pydantic converts input ([Pydantic: Mypy § init_typed](https://docs.pydantic.dev/latest/integrations/mypy/#init_typed)). A missing field is still an error.

**mypy checks against the Python that runs it.** Unless `--python-version` or `python_version` says otherwise, it uses the running interpreter's version ([The mypy command line § --python-version](https://mypy.readthedocs.io/en/stable/command_line.html#cmdoption-mypy-python-version)). A project whose floor is older than its environment's Python should set it to the floor. On 3.14, `from string.templatelib import Template`, a 3.14 module, passed mypy; with `--python-version 3.12` the same line failed.

## In this repo

mypy is the gate's third step and checks the code and the tests alike. The repo-wide convention: strict mode with the Pydantic plugin, in `pyproject.toml` (`6c3f50b:pyproject.toml:L26-28`).

### Map

| Piece | Code | Job |
|---|---|---|
| `strict = true` | `6c3f50b:pyproject.toml:L26-27` | Every function annotated, no bare generics. |
| Pydantic plugin | `6c3f50b:pyproject.toml:L28` | mypy sees model constructors and field types. |
| Checked paths | `6c3f50b:README.md:L56` | `mypy learning_curve tests`: the tests are typed too. |

### Traced flow: a batch of concepts, as mypy sees it

1. **Annotate.** `load` is generic over the adapter's type (`6c3f50b:learning_curve/cli.py:L23`):

   ```
   def load[T](adapter: TypeAdapter[T], file: str | None, context: dict[str, Any] | None = None) -> T:
   ```

2. **Infer.** `load(TypeAdapter(list[Concept]), args.file, context=context)` (`6c3f50b:learning_curve/notes.py:L36`) is inferred as `list[Concept]`, so `notes` gets typed concepts without a cast.
3. **Check, in the tests.** Every fixture parameter is annotated, such as `monkeypatch: pytest.MonkeyPatch` and `capsys: pytest.CaptureFixture[str]` (`6c3f50b:tests/test_validate.py:L37-39`), so a test that passes the wrong type to a helper fails the gate before it runs.
4. **Where checking stops.** Pydantic types a validator's `info.context` as `Any | None`, so `check_code_ref_exists` reads it through `(info.context or {}).get("line_count")` and handles `None` (`6c3f50b:learning_curve/models.py:L90-92`). From there on the value is `Any`, as the second rule says; the validator's tests cover it instead.

Notes: [mypy checks annotations you write; it adds none](../../concepts/mypy-checks-annotations-you-write-it-adds-none.md), [Same-typed arguments hide bugs from mypy](../../concepts/same-typed-arguments-hide-bugs-from-mypy.md), [A type parameter ties a function's return type to its argument](../../concepts/a-type-parameter-ties-a-function-s-return-type-to-its-argume.md), [A field named `date` shadows the `date` type](../../concepts/a-field-named-date-shadows-the-date-type.md)

## Footnotes

- `load[T]` uses the Python 3.12 type parameter syntax (PEP 695), so the floor cannot drop below 3.12.
- The lock pins mypy 2.4.1; the cited docs are for the current stable release.
- uv runs 3.14 here, so a later commit sets `python_version = "3.12"` to check against the floor (commit `ca44f16`); the tests still run on 3.14, see [`uv` and lock files](uv-and-lock-files.md).

## Sources

- [mypy: Getting started § Dynamic vs static typing](https://mypy.readthedocs.io/en/stable/getting_started.html#dynamic-vs-static-typing), accessed 2026-12-27
- [Welcome to mypy documentation](https://mypy.readthedocs.io/en/stable/index.html#welcome-to-mypy-documentation), accessed 2026-12-27
- [The mypy command line § --strict](https://mypy.readthedocs.io/en/stable/command_line.html#cmdoption-mypy-strict), accessed 2026-12-27
- [mypy: Getting started § Strict mode and configuration](https://mypy.readthedocs.io/en/stable/getting_started.html#strict-mode-and-configuration), accessed 2026-12-27
- [mypy: Dynamically typed code § Operations on Any values](https://mypy.readthedocs.io/en/stable/dynamic_typing.html#operations-on-any-values), accessed 2026-12-27
- [Pydantic: Mypy § init_typed](https://docs.pydantic.dev/latest/integrations/mypy/#init_typed), accessed 2026-12-27
- [The mypy command line § --python-version](https://mypy.readthedocs.io/en/stable/command_line.html#cmdoption-mypy-python-version), accessed 2026-12-27
