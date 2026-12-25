# Fixtures

## The concept

Every test needs a world to run in: a folder of files, a patched setting, captured output. Built by hand in each test, the setup repeats, and what one test leaves behind changes what the next one sees.

pytest builds that world from the test's signature. It collects functions named `test_*`, reads each one's parameter names, and fills every name from one of two places: a `@pytest.mark.parametrize` argument, or a *fixture* of that name, a function marked `@pytest.fixture` that pytest runs and whose result it passes in ([How to use fixtures § "Requesting" fixtures](https://docs.pytest.org/en/stable/how-to/fixtures.html#requesting-fixtures)). A name with neither is an error, even when a module global of that name exists:

```
GOOD = {"title": "Use uv"}

def test_title(GOOD):
    assert GOOD["title"]
```

```
E       fixture 'GOOD' not found
>       available fixtures: capfd, capfdbinary, caplog, capsys, ..., monkeypatch, ..., tmp_path, tmp_path_factory, tmpdir, tmpdir_factory
```

`GOOD` is a plain global, which a test reads by name in its body. As a parameter it asked pytest for a fixture called `GOOD`, and there is none.

**Arrange: built-in fixtures give each test a fresh copy.** pytest ships several ([Fixtures reference § Built-in fixtures](https://docs.pytest.org/en/stable/reference/fixtures.html#built-in-fixtures)); three cover most tests of file-writing code. `tmp_path` is an empty directory per test ([§ The tmp_path fixture](https://docs.pytest.org/en/stable/how-to/tmp_path.html#the-tmp-path-fixture)); `monkeypatch` sets attributes and environment variables and undoes every change after the test ([How to monkeypatch](https://docs.pytest.org/en/stable/how-to/monkeypatch.html#how-to-monkeypatch-mock-modules-and-environments)); `capsys` captures `sys.stdout` and `sys.stderr` for `readouterr()` ([§ Accessing captured output](https://docs.pytest.org/en/stable/how-to/capture-stdout-stderr.html#accessing-captured-output-from-a-test-function)). Two cases that each write a file and list the folder:

```
@pytest.mark.parametrize("name", ["a", "b"])
def test_fresh_dir(tmp_path, name):
    (tmp_path / name).write_text("x")
    print(sorted(p.name for p in tmp_path.iterdir()))
```

```
['a']
['b']
```

The second case did not see the first case's file: each case got its own directory.

**Arrange: parametrize turns one function into one test per case.** The names in the decorator's first argument are filled in order from each case ([How to parametrize § Parametrizing test functions](https://docs.pytest.org/en/stable/how-to/parametrize.html#pytest-mark-parametrize-parametrizing-test-functions)). Each case passes or fails alone, under an id: generated from the values, or set with `pytest.param(..., id=...)`, a keyword, not one more value:

```
@pytest.mark.parametrize(
    ("patch", "loc"),
    [({"title": " "}, "title"), pytest.param({"status": "x"}, "status", id="bad-status")],
)
```

```
test_ids.py::test_rejects[patch0-title] PASSED
test_ids.py::test_rejects[bad-status] PASSED
```

**Clean up: a fixture's code after `yield` runs after the test**, pass or fail ([How to use fixtures § yield fixtures](https://docs.pytest.org/en/stable/how-to/fixtures.html#yield-fixtures-recommended)):

```
@pytest.fixture
def repo(tmp_path):
    print("arrange")
    yield tmp_path
    print("cleanup")

def test_uses_repo(repo):
    print("act and assert")
```

```
test_ids.py::test_uses_repo arrange
act and assert
PASSEDcleanup
```

pytest printed `PASSED` before `cleanup`: the result was settled, then the fixture resumed.

**Filled by name, a fixture takes no arguments from the test.** Setup that differs per call, such as a repo holding a given file, is a plain helper the test calls with arguments, passing it a built-in fixture when it needs one. Write a fixture when setup needs cleanup or is shared unchanged across many tests.

This repo has no custom fixture. Its tests request the built-ins and hand them to helpers, as in `sha = commit_file(tmp_path, "d/a.py", "1\n2\n3\n")` (`6c3f50b:tests/test_code.py:L34`).

## In this repo

### Map

The suite defines no custom fixtures. It uses the three built-ins and plain helpers, some of which take a built-in as an argument.

| Helper | Code | Builds |
|---|---|---|
| `make_session` | `tests/test_course.py` | A transcript file and the hook payload pointing at it. |
| `seed_transcript` | `tests/test_notes.py` | A transcript with known entry markers, for citation checks. |
| `commit_file` | `d5c19cd:tests/test_code.py:L10-19` | A git repo with one commit; returns its hash. |
| `run` | `d5c19cd:tests/test_validate.py:L14-17` | Calls `main`, returns the exit code and parsed stdout. |
| `fake_line_count` | `d5c19cd:tests/test_models.py:L159-160` | A stand-in for git in the validation context. |

### Traced flow: testing a code-ref check without git, then with it

1. **Without git.** The validator reads a `line_count` function from the context, so a test passes a fake (`d5c19cd:tests/test_models.py:L159-174`):

   ```
   def fake_line_count(sha: str, path: str) -> int | None:
       return 20 if path == "models.py" else None

   @pytest.mark.parametrize(
       ("ref", "msg"),
       [...],  # three cases, listed below
   )
   def test_code_ref_checked_against_context(ref: str, msg: str) -> None:
       context = {"line_count": fake_line_count}
       with pytest.raises(ValidationError, match=msg):
           Source.model_validate({"kind": "code", "ref": ref}, context=context)
   ```

   The three cases: a file the fake does not know (`does not exist`), line 21 of a 20-line file, and a range ending at line 21 (both `only 20 lines`). One function, three runs, each reported separately. The validation context (Pydantic chapter) is what makes the fake possible: the model takes its outside state as an argument.

2. **With git.** `commit_file` builds a real repo in `tmp_path` (`d5c19cd:tests/test_code.py:L10-19`), and `code_context` is tested against it (`d5c19cd:tests/test_code.py:L22-27`):

   ```
   sha = commit_file(tmp_path, "d/a.py", "1\n2\n3\n")
   line_count = code_context(tmp_path)["line_count"]
   assert line_count(sha, "d/a.py") == 3
   assert line_count(sha, "missing.py") is None
   assert line_count(sha, "d") is None  # a tree, not a blob
   ```

   The last line pins the `cat-file blob` choice from chapter 2: a directory is not a file.

The split: many fast cases against a fake for the rule, a few cases against real git for the integration.

## Footnotes

- `test_models.py` is the heaviest user of parametrize, 13 decorators, with `pytest.param(..., id="2-blank-title")` so a failing case has a readable name (`d5c19cd:tests/test_models.py:L43-51`).
- `tmp_path` directories are kept for the last three runs, then removed ([§ Temporary directory location and retention](https://docs.pytest.org/en/stable/how-to/tmp_path.html#temporary-directory-location-and-retention)), so a failed test's files can be inspected afterward.

## Sources

- [How to use fixtures § "Requesting" fixtures](https://docs.pytest.org/en/stable/how-to/fixtures.html#requesting-fixtures), accessed 2026-12-24
- [How to use fixtures § yield fixtures](https://docs.pytest.org/en/stable/how-to/fixtures.html#yield-fixtures-recommended), accessed 2026-12-24
- [Fixtures reference § Built-in fixtures](https://docs.pytest.org/en/stable/reference/fixtures.html#built-in-fixtures), accessed 2026-12-18
- [How to use temporary directories § The tmp_path fixture](https://docs.pytest.org/en/stable/how-to/tmp_path.html#the-tmp-path-fixture), accessed 2026-12-24
- [How to use temporary directories § Temporary directory location and retention](https://docs.pytest.org/en/stable/how-to/tmp_path.html#temporary-directory-location-and-retention), accessed 2026-12-24
- [How to monkeypatch/mock modules and environments](https://docs.pytest.org/en/stable/how-to/monkeypatch.html#how-to-monkeypatch-mock-modules-and-environments), accessed 2026-12-24
- [How to capture stdout/stderr output § Accessing captured output from a test function](https://docs.pytest.org/en/stable/how-to/capture-stdout-stderr.html#accessing-captured-output-from-a-test-function), accessed 2026-12-24
- [How to parametrize § Parametrizing test functions](https://docs.pytest.org/en/stable/how-to/parametrize.html#pytest-mark-parametrize-parametrizing-test-functions), accessed 2026-12-24
