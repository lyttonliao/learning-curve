# Testing with pytest

Code is checked by running it, and checking it by hand does not repeat: the path you tried last week is not the one you broke today. A test suite reruns every check on every change, including the paths normal use rarely reaches, such as bad input or a missing program, and turns red when one of them breaks.

## The model

A pytest test is a plain function whose name starts with `test`, in a file named `test_*.py` or `*_test.py`. pytest *collects* them: it walks the directories it is given (or `testpaths` from its config), imports those files, and keeps every `test`-prefixed function, plus `test` methods of `Test`-prefixed classes ([Good Integration Practices § Conventions for Python test discovery](https://docs.pytest.org/en/stable/explanation/goodpractices.html#conventions-for-python-test-discovery)). It then runs each one in four steps ([Anatomy of a test](https://docs.pytest.org/en/stable/explanation/anatomy.html#anatomy-of-a-test)): *arrange* the world the code runs in, *act* with the one call under test, *assert* on what the call left behind, then *clean up*. The outcome is one of three: **passed** (the function returned), **failed** (an `assert` or the act raised), or **error** (the arrange or clean-up step raised, so the test never really ran).

The check is the ordinary `assert` statement. pytest rewrites the asserts in collected test files before they run, so a failure reports the values on each side ([How to write and report assertions § Asserting with the assert statement](https://docs.pytest.org/en/stable/how-to/assert.html#asserting-with-the-assert-statement)). One file, three functions:

```
def slugify(title: str) -> str:
    return title.lower().replace(" ", "-")

def test_slug():
    assert slugify("Use uv") == "use-uv"

def test_slug_trims():
    assert slugify(" Use uv ") == "use-uv"

def check_slug():
    assert slugify("x") == "y"
```

```
$ pytest -v test_slug.py
collected 2 items

test_slug.py::test_slug PASSED                                           [ 50%]
test_slug.py::test_slug_trims FAILED                                     [100%]

    def test_slug_trims():
>       assert slugify(" Use uv ") == "use-uv"
E       AssertionError: assert '-use-uv-' == 'use-uv'
```

pytest collected two items, not three: `check_slug` does not start with `test`, so it never runs, and its wrong assert never fails. The failure shows the actual value, `'-use-uv-'`, with no message written for it. `unittest`, the standard library's framework, needs a `TestCase` subclass and its `assertEqual`-style methods to get the same report ([unittest § Organizing test code](https://docs.python.org/3/library/unittest.html#organizing-test-code)); pytest takes plain functions and plain `assert`.

| Part of the model | Question | Section |
|---|---|---|
| Arrange and clean up | How does a test get its setup, and lose it after? | Fixtures |
| What arrange inherits | What does the test read that it never set? | Isolating the environment |
| Act | How does a test call a CLI without a process? | Testing a CLI in-process |
| Inputs and asserts | Would broken code give a different result? | Designing test inputs |
| The outcome | Does the test turn red when the code breaks? | Proving a test fails |

The suite at `6c3f50b` holds 140 test functions in ten files under `tests/`, the one directory pytest collects (`6c3f50b:pyproject.toml:L30-31`); none of them spawns a CLI. Changing a model, a CLI or a writer means knowing which tests pin it and how they build the files, stdin and git history it reads. Two of those paths are guarantees the design names: a bad citation never reaches disk, and the hook never blocks a session from ending ([ADR 0015](../../decisions/0015-the-sessionend-hook-fails-open.md)).

## Sections

1. [Fixtures](fixtures.md) (used): arrange and clean up.
2. [Isolating the environment](isolating-the-environment.md) (used): what arrange inherits.
3. [Testing a CLI in-process](testing-a-cli-in-process.md) (used): act.
4. [Designing test inputs](designing-test-inputs.md) (used): inputs and asserts that tell code apart.
5. [Proving a test fails](proving-a-test-fails.md) (context): whether the outcome can be red.

The repo pins pytest 9.2.0 in its lock file; the cited docs are pytest's stable docs, 9.x.

## Sources

- [Good Integration Practices § Conventions for Python test discovery](https://docs.pytest.org/en/stable/explanation/goodpractices.html#conventions-for-python-test-discovery), accessed 2026-12-27
- [Anatomy of a test](https://docs.pytest.org/en/stable/explanation/anatomy.html#anatomy-of-a-test), accessed 2026-12-24
- [How to write and report assertions § Asserting with the assert statement](https://docs.pytest.org/en/stable/how-to/assert.html#asserting-with-the-assert-statement), accessed 2026-12-27
- [unittest § Organizing test code](https://docs.python.org/3/library/unittest.html#organizing-test-code), accessed 2026-12-27
