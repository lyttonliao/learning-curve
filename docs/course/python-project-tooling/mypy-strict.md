# mypy strict

## The concept

A wrong type shows up only when the line that misuses it runs, and tests run some paths, not all. A type checker reads every path without running any of them.

mypy gives every expression a type, starting from the annotations and inferring the rest. Where there is no annotation, the type is `Any`, which every operation accepts. By default mypy does not check the body of an unannotated function at all: it "will not type check dynamically typed functions" ([mypy: Getting started § Dynamic vs static typing](https://mypy.readthedocs.io/en/stable/getting_started.html#dynamic-vs-static-typing)). Two functions with the same bug, one annotated:

```
$ cat m.py
def total(prices):
    return sum(prices) + "tax"


def add(x: int) -> int:
    return x + "1"
$ mypy m.py
m.py:6: error: Unsupported operand types for + ("int" and "str")  [operator]
Found 1 error in 1 file (checked 1 source file)
```

mypy reported `add` and passed `total`. With no annotations, `total` was never checked.

**Annotations: `--strict` makes every function annotated.** Strict turns on a set of flags, among them `--disallow-untyped-defs` ([The mypy command line § --strict](https://mypy.readthedocs.io/en/stable/command_line.html#cmdoption-mypy-strict)). On the same file it reports what default mode skipped:

```
$ mypy --strict m.py
m.py:1: error: Function is missing a type annotation  [no-untyped-def]
m.py:6: error: Unsupported operand types for + ("int" and "str")  [operator]
```

It flags the missing annotation, not the bug inside: the bug shows once `total` is annotated. The set of flags strict turns on can change between mypy versions.

**`Any`: one untyped value turns off checking downstream.** Anything derived from an `Any` is `Any` too ([mypy: Dynamically typed code § Operations on Any values](https://mypy.readthedocs.io/en/stable/dynamic_typing.html#operations-on-any-values)). `json.loads` returns `Any`, so even strict mode passes the bad addition and catches only the return:

```
$ cat a.py
import json


def count(raw: str) -> int:
    data = json.loads(raw)
    return data["n"] + "x"
$ mypy --strict a.py
a.py:6: error: Returning Any from function declared to return "int"  [no-any-return]
```

Data read from outside, such as JSON, a file or an environment variable, needs a type at the point it enters: a model that validates it, or a `cast` the code can defend.

**Generated code: a library that builds code at run time needs a plugin.** mypy sees only the code as written. Pydantic builds a model's `__init__` from its fields at run time, and converts input, so `level="2"` becomes `2`. Without the plugin mypy rejects a call Pydantic accepts. Both config files set `strict = True`; the second adds `plugins = pydantic.mypy`:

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

The plugin writes the `__init__` signature for mypy and types each field as `Any` in it, unless `init_typed` is set, because Pydantic converts input ([Pydantic: Mypy § init_typed](https://docs.pydantic.dev/latest/integrations/mypy/#init_typed)). A missing field is still an error.

This repo runs strict with the Pydantic plugin, on the code and the tests (`6c3f50b:pyproject.toml:L26-28`).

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
- mypy checks against the Python that runs it unless `--python-version` says otherwise ([The mypy command line § --python-version](https://mypy.readthedocs.io/en/stable/command_line.html#cmdoption-mypy-python-version)). uv runs 3.14 here, so this repo sets `python_version = "3.12"` to check against the floor (commit `ca44f16`); the tests still run on 3.14, see [`uv` and lock files](uv-and-lock-files.md).

## Sources

- [mypy: Getting started § Dynamic vs static typing](https://mypy.readthedocs.io/en/stable/getting_started.html#dynamic-vs-static-typing), accessed 2026-12-24
- [The mypy command line § --strict](https://mypy.readthedocs.io/en/stable/command_line.html#cmdoption-mypy-strict), accessed 2026-12-24
- [mypy: Dynamically typed code § Operations on Any values](https://mypy.readthedocs.io/en/stable/dynamic_typing.html#operations-on-any-values), accessed 2026-12-24
- [Pydantic: Mypy § init_typed](https://docs.pydantic.dev/latest/integrations/mypy/#init_typed), accessed 2026-12-24
- [The mypy command line § --python-version](https://mypy.readthedocs.io/en/stable/command_line.html#cmdoption-mypy-python-version), accessed 2026-12-24
