# Designing test inputs

## The concept

A test can run the right code path, pass, and still miss the bug it was written for, because on its inputs the broken code gives the same result as the correct code.

A test tells two versions of the code apart only on an input where their results differ, and only if the assert looks at the difference. So for each bug a test targets, ask what the buggy version would do with this input and what it would leave behind. A rule "the first yes wins", tested against a version that scans from the bottom and so lets the last yes win:

```
@pytest.mark.parametrize("pick", [first_yes, last_yes])
def test_one_yes(pick):
    assert pick([False, True, False]) == 2
```

```
test_inputs.py::test_one_yes[first_yes] PASSED
test_inputs.py::test_one_yes[last_yes] PASSED
```

With a single yes, the first and the last yes are the same one, so both versions return 2. The test runs the rule and cannot see it.

**Inputs: a rule that picks among candidates needs candidates that disagree.** Add a second yes, and the versions split:

```
def test_two_yes(pick):
    assert pick([False, True, True]) == 2
```

```
test_inputs.py::test_two_yes[first_yes] PASSED
test_inputs.py::test_two_yes[last_yes] FAILED
E   assert 3 == 2
```

The same holds for any order, priority or precedence: a sort by date needs rows whose date order differs from their insertion order; a tie-break needs a tie.

**Observation: a guarantee about what did not happen needs an assert on the absence.** "Invalid input writes nothing" holds only if nothing exists afterward, and the exit code cannot show that. A `save` that creates `docs/` before it validates still returns 1:

```
def test_exit_code_only(tmp_path):
    assert save(tmp_path, {"title": " "}) == 1

def test_writes_nothing(tmp_path):
    assert save(tmp_path, {"title": " "}) == 1
    assert not (tmp_path / "docs").exists()
```

```
test_inputs.py::test_exit_code_only PASSED
test_inputs.py::test_writes_nothing FAILED
E   AssertionError: assert not True
```

**Act: only the call under test goes inside `pytest.raises`.** The block passes when *any* statement in it raises the expected type, so a setup line that raises first ends the block before the act runs ([Ruff § PT012](https://docs.astral.sh/ruff/rules/pytest-raises-with-multiple-statements/#why-is-this-bad)). Here the payload has a typo, and `json.JSONDecodeError` is a subclass of `ValueError`:

```
def test_blank_title_two_calls():
    with pytest.raises(ValueError):
        payload = load('{"title": " ",}')  # trailing comma: load raises first
        check(payload)

def test_blank_title_one_call():
    payload = load('{"title": " ",}')
    with pytest.raises(ValueError):
        check(payload)
```

```
test_inputs.py::test_blank_title_two_calls PASSED
test_inputs.py::test_blank_title_one_call FAILED
E   json.decoder.JSONDecodeError: Illegal trailing comma before end of object: line 1 column 14 (char 13)
```

The first test passed without calling `check`. Arranged outside the block, the broken setup fails loudly. Pydantic's `ValidationError` is also a `ValueError`, so a payload that stopped validating would satisfy `pytest.raises(ValueError)` the same way.

This repo pins the absence with a comment saying why: `# The exit code alone would pass even if docs/ were created before validation.` (`6c3f50b:tests/test_adr.py:L121`).

## In this repo

### Map

| Guarantee | Input or assert that tells versions apart | Code |
|---|---|---|
| `pending` orders by session start | queues `late` before `early`, so queue order and start order disagree | `6c3f50b:tests/test_course.py:L79-85` |
| `outline` ranks by importance, then gap cost | `Low` and `Severe` tie on importance 2 and differ on gap cost | `6c3f50b:tests/test_course.py:L193-213` |
| a bad `session_id` is rejected before any write | asserts the transcripts folder is empty | `6c3f50b:tests/test_course.py:L62-68` |
| an opted-out project is untouched | asserts `.course/` does not exist | `6c3f50b:tests/test_course.py:L57-59` |
| invalid ADR or note input writes nothing | asserts `docs/` does not exist | `6c3f50b:tests/test_adr.py:L113-122`, `6c3f50b:tests/test_notes.py:L44-49` |

`test_bad_session_id_is_rejected_before_any_write` builds its payload above the `pytest.raises` block, which holds only the act (`6c3f50b:tests/test_course.py:L64-67`); commit `0c55e5c` moved setup out of such blocks across the suite.

### Traced flow: `adr` with a blank title

`test_main_invalid_input_writes_nothing` (`6c3f50b:tests/test_adr.py:L113-122`) checks three things a broken `main` could get wrong, one assert each.

1. **Arrange.** The payload is the passing one with one field changed, `{**GOOD, "title": "   "}`, written to `tmp_path / "decision.json"` (`6c3f50b:tests/test_adr.py:L116-117`). Any failure can only come from the title.
2. **Act.** `main([str(payload), "--root", str(tmp_path)])` (`6c3f50b:tests/test_adr.py:L118`). `main` loads and validates first, and returns through `fail` on a `PayloadError` before `write_adr` runs (`6c3f50b:learning_curve/adr.py:L105-113`).
3. **Assert the status**: `== 1`.
4. **Assert the reason.** Errors print as JSON on stdout ([ADR 0005](../../decisions/0005-validation-errors-print-as-json-on-stdout.md)). The problem: `validate`'s main reader is Claude, which needs errors as JSON. The options: stdout, one stream for results and errors, or stderr by convention. The choice: stdout, where "the JSON body's `type` tells failures apart" (`6c3f50b:docs/decisions/0005-validation-errors-print-as-json-on-stdout.md:L17`). So the test reads `out["errors"][0]["loc"] == ["title"]` (`6c3f50b:tests/test_adr.py:L119-120`): status 1 for a different reason would fail here.
5. **Assert the absence**: `not (tmp_path / "docs").exists()` (`6c3f50b:tests/test_adr.py:L122`), the guarantee in the docstring of `main`, "Invalid input creates nothing" (`6c3f50b:learning_curve/adr.py:L96-97`).

## Footnotes

- Ruff's PT012 counts statements, so one statement with nested calls, such as `check(load(text))`, passes the lint and still has two calls that can raise ([Ruff § PT012](https://docs.astral.sh/ruff/rules/pytest-raises-with-multiple-statements/#what-it-does)). This repo's Ruff config does not select the `PT` rules (`6c3f50b:pyproject.toml:L24`).

## Sources

- [Ruff § pytest-raises-with-multiple-statements (PT012): What it does](https://docs.astral.sh/ruff/rules/pytest-raises-with-multiple-statements/#what-it-does), accessed 2026-12-24
- [Ruff § pytest-raises-with-multiple-statements (PT012): Why is this bad?](https://docs.astral.sh/ruff/rules/pytest-raises-with-multiple-statements/#why-is-this-bad), accessed 2026-12-24
