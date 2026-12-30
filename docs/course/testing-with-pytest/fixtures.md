# Fixtures

## The concept

Every test needs a world to run in: a folder of files, a database with known rows, a patched setting. Built by hand inside each test, the setup repeats, its cleanup is skipped when an assert fails halfway, and what one test leaves behind changes what the next one sees.

### What a fixture is

A fixture is a function that builds one piece of a test's world, which pytest runs for any test that asks for it and passes in as an argument ([About fixtures § What fixtures are](https://docs.pytest.org/en/stable/explanation/fixtures.html#what-fixtures-are)). It is the arrange step, and its clean-up, written once. Its life has four stages:

1. **Define.** Decorate a function with `@pytest.fixture`. Put it in the test file, or in a `conftest.py`, which makes it available to every test in that directory and below without an import ([Fixtures reference § conftest.py](https://docs.pytest.org/en/stable/reference/fixtures.html#conftest-py-sharing-fixtures-across-multiple-files)).
2. **Request.** A test asks for a fixture by naming it as a parameter. A fixture can request other fixtures the same way ([How to use fixtures § Fixtures can request other fixtures](https://docs.pytest.org/en/stable/how-to/fixtures.html#fixtures-can-request-other-fixtures)).
3. **Set up.** Before the test body runs, pytest runs each requested fixture, in dependency order, and passes its return or `yield` value in. Within one test a fixture runs once, however many times it is requested; its result is cached ([§ Fixtures can be requested more than once per test](https://docs.pytest.org/en/stable/how-to/fixtures.html#fixtures-can-be-requested-more-than-once-per-test-return-values-are-cached)).
4. **Tear down.** After the test, pytest resumes each fixture that yielded and runs the code after its `yield`, in reverse order ([§ yield fixtures](https://docs.pytest.org/en/stable/how-to/fixtures.html#yield-fixtures-recommended)).

pytest also ships built-in fixtures ([Fixtures reference § Built-in fixtures](https://docs.pytest.org/en/stable/reference/fixtures.html#built-in-fixtures)); three cover most tests of code that writes files or prints: `tmp_path`, an empty directory per test ([§ The tmp_path fixture](https://docs.pytest.org/en/stable/how-to/tmp_path.html#the-tmp-path-fixture)); `monkeypatch`, which sets attributes and environment variables and undoes them after the test ([How to monkeypatch](https://docs.pytest.org/en/stable/how-to/monkeypatch.html#how-to-monkeypatch-mock-modules-and-environments)); `capsys`, which captures stdout and stderr ([§ Accessing captured output](https://docs.pytest.org/en/stable/how-to/capture-stdout-stderr.html#accessing-captured-output-from-a-test-function)).

A fixture that builds a notes folder on top of `tmp_path`, written and requested:

```
@pytest.fixture
def notes_dir(tmp_path):
    d = tmp_path / "notes"
    d.mkdir()
    (d / "a.md").write_text("# A\n")
    print("set up")
    yield d
    print("tear down")

def test_lists_notes(notes_dir):
    print("test body")
    assert [p.name for p in notes_dir.iterdir()] == ["a.md"]
```

```
$ pytest -v -s test_repo.py
test_repo.py::test_lists_notes set up
test body
PASSEDtear down
```

pytest saw the parameter `notes_dir`, ran the fixture up to `yield` (which first needed `tmp_path`), ran the test, settled the result, then resumed the fixture. When the fixture itself breaks, here by writing into a `notes/` it never created, the test does not fail; it errors, and its body never runs ([About fixtures § Fixture errors](https://docs.pytest.org/en/stable/explanation/fixtures.html#fixture-errors)):

```
ERROR at setup of test_lists_notes
E       FileNotFoundError: [Errno 2] No such file or directory: ...
ERROR test_broken.py::test_lists_notes - FileNotFoundError: [Errno 2] No such...
1 error in 0.13s
```

**What `setUp` does not do.** `unittest` puts setup in one `setUp` method per `TestCase` class, which runs before every test method in that class ([unittest § Organizing test code](https://docs.python.org/3/library/unittest.html#organizing-test-code)), whether or not the test uses what it built; sharing it means inheriting the class. A fixture is named, so each test requests only what it needs, and one fixture can build on another ([About fixtures § Improvements over xUnit-style setup/teardown functions](https://docs.pytest.org/en/stable/explanation/fixtures.html#improvements-over-xunit-style-setup-teardown-functions)).

### Rules

**A parameter is filled by a fixture or by parametrize, nothing else.** A module global is not a fixture, even with the same name:

```
GOOD = {"title": "Use uv"}

def test_title(GOOD):
    assert GOOD["title"]
```

```
E       fixture 'GOOD' not found
>       available fixtures: capfd, capfdbinary, caplog, capsys, ..., monkeypatch, ..., tmp_path, tmp_path_factory, tmpdir, tmpdir_factory
```

A test reads a global in its body; as a parameter, it asked pytest for a fixture.

**Scope sets what tests share, and the default shares nothing.** A fixture runs once per test unless it says otherwise; `scope="module"`, `"session"` and others run it once for many tests and hand each the same object ([§ Scope](https://docs.pytest.org/en/stable/how-to/fixtures.html#scope-sharing-fixtures-across-classes-modules-packages-or-session)). A wider scope suits a costly, read-only resource. Given a mutable value, one test sees another's changes:

```
@pytest.fixture(scope="module")
def seen():
    return []

def test_first(seen):
    seen.append("first")
    assert seen == ["first"]

def test_second(seen):
    seen.append("second")
    assert seen == ["second"]
```

```
E       AssertionError: assert ['first', 'second'] == ['second']
1 failed, 1 passed in 0.01s
```

**Parametrize turns one function into one test per case.** `@pytest.mark.parametrize` fills the named parameters from each case in turn ([How to parametrize § Parametrizing test functions](https://docs.pytest.org/en/stable/how-to/parametrize.html#pytest-mark-parametrize-parametrizing-test-functions)). Each case passes or fails alone, under an id generated from its values or set with `pytest.param(..., id=...)`:

```
@pytest.mark.parametrize(
    ("title", "slug"),
    [("Use uv", "use-uv"), pytest.param(" Use uv ", "use-uv", id="padded")],
)
def test_slug(title, slug):
    assert slugify(title) == slug
```

```
test_ids.py::test_slug[Use uv-use-uv] PASSED
test_ids.py::test_slug[padded] PASSED
```

**Tear-down runs whether the test passed or failed.** Code after `yield` is the place for clean-up that must happen, such as stopping a server or deleting a record:

```
@pytest.fixture
def server():
    print("start")
    yield "http://localhost:8000"
    print("stop")

def test_fails(server):
    assert server.endswith(":9000")
```

```
test_teardown.py::test_fails start
FAILEDstop
```

**A fixture takes no arguments from the test, so per-test setup is a helper.** pytest fills a fixture by name and calls it with nothing the test chose. Setup that differs per test, such as a repo holding a given file, is a plain function the test calls, passing it a built-in fixture when it needs one; or a fixture that returns such a function ([How to use fixtures § Factories as fixtures](https://docs.pytest.org/en/stable/how-to/fixtures.html#factories-as-fixtures)). Write a fixture when the setup needs clean-up or is shared unchanged by many tests.

## In this repo

The suite builds every test's world from three built-ins, `tmp_path`, `monkeypatch` and `capsys`, and defines no fixture of its own and no `conftest.py`. Its one convention: setup that differs per test is a plain helper that takes `tmp_path` (or a path inside it) as an argument.

### Map

| Helper | Code | Builds |
|---|---|---|
| `commit_file` | `6c3f50b:tests/test_code.py:L15-30` | A git repo with one commit; returns its hash. |
| `make_session` | `6c3f50b:tests/test_course.py:L14-20` | A transcript file and the hook payload pointing at it. |
| `seed_transcript` | `6c3f50b:tests/test_notes.py:L14-19` | A 48-line transcript with known entry markers, for citation checks. |
| `run` | `6c3f50b:tests/test_validate.py:L14-17` | Calls `main`, returns the exit code and parsed stdout. |
| `fake_line_count` | `6c3f50b:tests/test_models.py:L159-160` | A stand-in for git in the validation context. |

### Traced flow: `test_files_rejects`, from request to tear-down

`files` prints numbered lines of committed files; this test checks that it refuses a missing file and a binary one (`6c3f50b:tests/test_code.py:L53-63`).

1. **Request.** The signature is `(tmp_path, name, text, ask, match)`. Four names come from the parametrize list, two cases; `tmp_path` is a built-in fixture. pytest runs the function twice, once per case.
2. **Set up.** For each case pytest makes a new empty `tmp_path`. The test then calls the helper with what differs per case: `sha = commit_file(tmp_path, name, text)` (`6c3f50b:tests/test_code.py:L61`), which runs `git init`, writes the file and commits it.
3. **Act and assert.** `files(tmp_path, sha, [ask])` runs inside `pytest.raises(ValueError, match=match)` (`6c3f50b:tests/test_code.py:L62-63`): the first case expects `does not exist`, the second `binary`.
4. **Tear down.** The test writes no clean-up. Each repo lives in its own `tmp_path`, so the second case never sees the first case's commit, and pytest removes old directories itself.

The same split runs through the suite: many fast cases against a fake for a rule, a few against real git for the integration. `test_code_ref_checked_against_context` checks three bad code refs against `fake_line_count`, with no repo at all (`6c3f50b:tests/test_models.py:L163-174`); `test_code_context_counts_lines_at_commit` checks the real line counter on one commit (`6c3f50b:tests/test_code.py:L33-38`). The fake works because the model takes its outside state as an argument (see [Validation context](../data-validation-with-pydantic/validation-context.md)).

Notes: [`tmp_path` isolates tests that write files](../../concepts/tmp-path-isolates-tests-that-write-files.md), [pytest fills test parameters only from parametrize and fixtures](../../concepts/pytest-fills-test-parameters-only-from-parametrize-and-fixtu.md), [`pytest.param` ids label parametrized cases](../../concepts/pytest-param-ids-label-parametrized-cases.md)

## Footnotes

- `test_models.py` is the heaviest user of parametrize, 13 decorators, with ids such as `pytest.param(..., id="2-blank-title")` so a failing case has a readable name (`6c3f50b:tests/test_models.py:L43-51`).
- `tmp_path` directories are kept for the last three runs, then removed ([§ Temporary directory location and retention](https://docs.pytest.org/en/stable/how-to/tmp_path.html#temporary-directory-location-and-retention)), so a failed test's files can be inspected afterward.

## Sources

- [About fixtures § What fixtures are](https://docs.pytest.org/en/stable/explanation/fixtures.html#what-fixtures-are), accessed 2026-12-27
- [About fixtures § Fixture errors](https://docs.pytest.org/en/stable/explanation/fixtures.html#fixture-errors), accessed 2026-12-27
- [About fixtures § Improvements over xUnit-style setup/teardown functions](https://docs.pytest.org/en/stable/explanation/fixtures.html#improvements-over-xunit-style-setup-teardown-functions), accessed 2026-12-27
- [Fixtures reference § conftest.py: sharing fixtures across multiple files](https://docs.pytest.org/en/stable/reference/fixtures.html#conftest-py-sharing-fixtures-across-multiple-files), accessed 2026-12-27
- [Fixtures reference § Built-in fixtures](https://docs.pytest.org/en/stable/reference/fixtures.html#built-in-fixtures), accessed 2026-12-18
- [How to use fixtures § Fixtures can request other fixtures](https://docs.pytest.org/en/stable/how-to/fixtures.html#fixtures-can-request-other-fixtures), accessed 2026-12-27
- [How to use fixtures § Fixtures can be requested more than once per test](https://docs.pytest.org/en/stable/how-to/fixtures.html#fixtures-can-be-requested-more-than-once-per-test-return-values-are-cached), accessed 2026-12-27
- [How to use fixtures § Scope: sharing fixtures across classes, modules, packages or session](https://docs.pytest.org/en/stable/how-to/fixtures.html#scope-sharing-fixtures-across-classes-modules-packages-or-session), accessed 2026-12-27
- [How to use fixtures § yield fixtures](https://docs.pytest.org/en/stable/how-to/fixtures.html#yield-fixtures-recommended), accessed 2026-12-24
- [How to use fixtures § Factories as fixtures](https://docs.pytest.org/en/stable/how-to/fixtures.html#factories-as-fixtures), accessed 2026-12-27
- [How to use temporary directories § The tmp_path fixture](https://docs.pytest.org/en/stable/how-to/tmp_path.html#the-tmp-path-fixture), accessed 2026-12-24
- [How to use temporary directories § Temporary directory location and retention](https://docs.pytest.org/en/stable/how-to/tmp_path.html#temporary-directory-location-and-retention), accessed 2026-12-24
- [How to monkeypatch/mock modules and environments](https://docs.pytest.org/en/stable/how-to/monkeypatch.html#how-to-monkeypatch-mock-modules-and-environments), accessed 2026-12-24
- [How to capture stdout/stderr output § Accessing captured output from a test function](https://docs.pytest.org/en/stable/how-to/capture-stdout-stderr.html#accessing-captured-output-from-a-test-function), accessed 2026-12-24
- [How to parametrize § Parametrizing test functions](https://docs.pytest.org/en/stable/how-to/parametrize.html#pytest-mark-parametrize-parametrizing-test-functions), accessed 2026-12-24
- [unittest § Organizing test code](https://docs.python.org/3/library/unittest.html#organizing-test-code), accessed 2026-12-27
