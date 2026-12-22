# Fixtures

## The concept

A fixture is the arrange step of a test, as a function. A test names a fixture as a parameter; pytest calls the fixture and passes its result in ([About fixtures § What fixtures are](https://docs.pytest.org/en/stable/explanation/fixtures.html#what-fixtures-are)). Custom fixtures are functions decorated with `@pytest.fixture`. pytest also ships built-in fixtures ([Fixtures reference § Built-in fixtures](https://docs.pytest.org/en/stable/reference/fixtures.html#built-in-fixtures)); three cover most tests of file-writing code:

| Fixture | Gives the test | Undone after |
|---|---|---|
| `tmp_path` | "a temporary directory unique to each test function", as a `pathlib.Path` ([§ The tmp_path fixture](https://docs.pytest.org/en/stable/how-to/tmp_path.html#the-tmp-path-fixture)) | Kept for a few runs, then removed |
| `monkeypatch` | `setattr`, `setenv`, `chdir` and more; "all modifications will be undone after the requesting test function or fixture has finished" ([How to monkeypatch](https://docs.pytest.org/en/stable/how-to/monkeypatch.html#how-to-monkeypatch-mock-modules-and-environments)) | Each test |
| `capsys` | `readouterr()`, returning `out` and `err` captured from `sys.stdout` and `sys.stderr` ([§ Accessing captured output](https://docs.pytest.org/en/stable/how-to/capture-stdout-stderr.html#accessing-captured-output-from-a-test-function)) | Each test |

A plain helper function is the other option for setup. A fixture earns its keep when setup needs teardown, caching or sharing across files; a helper that only builds data is simpler to read and call with arguments.

**Parametrize** runs one test over many inputs: `@pytest.mark.parametrize("test_input,expected", [...])` runs the test once per tuple, and a failure names the case that failed ([§ Parametrizing test functions](https://docs.pytest.org/en/stable/how-to/parametrize.html#pytest-mark-parametrize-parametrizing-test-functions)).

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
- `commit_file` passes `user.name`, `user.email` and `commit.gpgsign=false` with `-c` so a commit works on any machine (`d5c19cd:tests/test_code.py:L12-17`).

## Sources

- [About fixtures § What fixtures are](https://docs.pytest.org/en/stable/explanation/fixtures.html#what-fixtures-are), accessed 2026-12-18
- [Fixtures reference § Built-in fixtures](https://docs.pytest.org/en/stable/reference/fixtures.html#built-in-fixtures), accessed 2026-12-18
- [How to use temporary directories § The tmp_path fixture](https://docs.pytest.org/en/stable/how-to/tmp_path.html#the-tmp-path-fixture), accessed 2026-12-18
- [How to monkeypatch/mock modules and environments](https://docs.pytest.org/en/stable/how-to/monkeypatch.html#how-to-monkeypatch-mock-modules-and-environments), accessed 2026-12-18
- [How to capture stdout/stderr output § Accessing captured output from a test function](https://docs.pytest.org/en/stable/how-to/capture-stdout-stderr.html#accessing-captured-output-from-a-test-function), accessed 2026-12-18
- [How to parametrize § Parametrizing test functions](https://docs.pytest.org/en/stable/how-to/parametrize.html#pytest-mark-parametrize-parametrizing-test-functions), accessed 2026-12-18
