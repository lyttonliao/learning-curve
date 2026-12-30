# Designing test inputs

## The concept

A test can run the right code, pass, and still miss the bug it was written for, because on its inputs the broken code gives the same result as the correct code.

### What a discriminating input is

A test tells two versions of the code apart only on an input where their results differ, and only if the assert looks at the difference. Designing a test is choosing that input and that assert, in four stages:

1. **Name the bug.** Write down the wrong version the test must catch: the bottom-up scan, the `<` that should be `<=`, the folder created before the check.
2. **Choose an input** on which the wrong version's result differs from the right one's.
3. **Act** with only the call under test.
4. **Assert** on the part of the result where the two versions differ.

A rule "the first yes wins", tested against a version that scans from the bottom, so the last yes wins:

```
@pytest.mark.parametrize("pick", [first_yes, last_yes])
def test_one_yes(pick):
    assert pick([False, True, False]) == 2
    assert pick([]) == 0
```

```
test_pick.py::test_one_yes[first_yes] PASSED
test_pick.py::test_one_yes[last_yes] PASSED
```

With a single yes, the first and the last yes are the same one, so both versions return 2. The test runs the rule and cannot see it. Give it a second yes, so the candidates disagree:

```
@pytest.mark.parametrize("pick", [first_yes, last_yes])
def test_two_yes(pick):
    assert pick([False, True, True]) == 2
```

```
test_pick.py::test_two_yes[first_yes] PASSED
test_pick.py::test_two_yes[last_yes] FAILED
E       assert 3 == 2
```

The same holds for any order, priority or precedence: a sort by date needs rows whose date order differs from their insertion order; a tie-break needs a tie.

**What coverage does not measure.** coverage.py records which lines ran during the tests, and with `--branch` which way each `if` and loop went ([Branch coverage measurement](https://coverage.readthedocs.io/en/latest/branch.html#branch-coverage-measurement)). `test_one_yes` alone gives both versions 100% branch coverage:

```
Name      Stmts   Miss Branch BrPart  Cover   Missing
-----------------------------------------------------
pick.py      10      0      8      0   100%
```

Coverage shows which code no test reached. It cannot show that a test which reached the code would notice it changing.

### Rules

**A limit needs the values on both sides of it (choose an input).** A cap of 3 written as `n < MAX` instead of `n <= MAX` gives the same answer for 1 and for 9; only 3 tells them apart:

```
test_limit.py::test_far_from_limit[1-True-accepts_bug] PASSED
test_limit.py::test_far_from_limit[9-False-accepts_bug] PASSED
test_limit.py::test_at_limit[3-True-accepts_bug] FAILED
test_limit.py::test_at_limit[4-False-accepts_bug] PASSED
E       assert False is True
```

Test the limit itself and the first value past it.

**A guarantee about what did not happen needs an assert on the absence (assert).** "Invalid input writes nothing" holds only if nothing exists afterward, and the exit code cannot show that. A `save` that creates `docs/` before it validates still returns 1:

```
def test_exit_code_only(tmp_path):
    assert save(tmp_path, {"title": " "}) == 1

def test_writes_nothing(tmp_path):
    assert save(tmp_path, {"title": " "}) == 1
    assert not (tmp_path / "docs").exists()
```

```
test_save.py::test_exit_code_only PASSED
test_save.py::test_writes_nothing FAILED
E       AssertionError: assert not True
```

**Only the call under test goes inside `pytest.raises` (act).** The block passes when any statement in it raises the expected type, or a subclass of it ([API reference § pytest.raises](https://docs.pytest.org/en/stable/reference/reference.html#pytest-raises)), so a setup line that raises first ends the block before the act runs ([Ruff § PT012](https://docs.astral.sh/ruff/rules/pytest-raises-with-multiple-statements/#why-is-this-bad)). Here the payload has a typo, and `json.JSONDecodeError` is a subclass of `ValueError`:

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
test_save.py::test_blank_title_two_calls PASSED
test_save.py::test_blank_title_one_call FAILED
E           json.decoder.JSONDecodeError: Illegal trailing comma before end of object: line 1 column 14 (char 13)
```

The first test passed without calling `check`. Arranged outside the block, the broken setup fails loudly. Pydantic's `ValidationError` is also a `ValueError`, so a payload that stopped validating would satisfy `pytest.raises(ValueError)` the same way.

## In this repo

The suite pins two kinds of guarantee this way: ordering rules, with inputs whose orders disagree, and no-write guarantees, with an assert that a folder does not exist. Its convention for a bad input is the passing payload with one field changed, `{**GOOD, "title": "   "}`, so a failure can only come from that field (`6c3f50b:tests/test_adr.py:L117`).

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

1. **Name the bug.** `main`'s docstring promises "Invalid input creates nothing" (`6c3f50b:learning_curve/adr.py:L96-97`). The wrong versions: one that fails for some other reason, and one that creates `docs/` before validating.
2. **Choose an input.** The passing payload with a blank title, written to `tmp_path / "decision.json"` (`6c3f50b:tests/test_adr.py:L116-117`). Any failure can only come from the title.
3. **Act.** `main([str(payload), "--root", str(tmp_path)])` (`6c3f50b:tests/test_adr.py:L118`). `main` loads and validates first, and returns through `fail` on a `PayloadError` before `write_adr` runs (`6c3f50b:learning_curve/adr.py:L105-113`).
4. **Assert**, three times:
   - The status: `== 1`.
   - The reason. Errors print as JSON on stdout ([ADR 0005](../../decisions/0005-validation-errors-print-as-json-on-stdout.md)). The problem: `validate`'s main reader is Claude, which needs errors as JSON. The options: stdout, one stream for results and errors, or stderr by convention. The choice: stdout, where "the JSON body's `type` tells failures apart" (`6c3f50b:docs/decisions/0005-validation-errors-print-as-json-on-stdout.md:L17`). So the test reads `out["errors"][0]["loc"] == ["title"]` (`6c3f50b:tests/test_adr.py:L119-120`): status 1 for a different reason fails here.
   - The absence: `not (tmp_path / "docs").exists()`, under a comment saying why: `# The exit code alone would pass even if docs/ were created before validation.` (`6c3f50b:tests/test_adr.py:L121-122`).

Notes: [A test of an ordering rule needs conflicting inputs](../../concepts/a-test-of-an-ordering-rule-needs-conflicting-inputs.md), [Test a no-side-effect guarantee by asserting the absence](../../concepts/test-a-no-side-effect-guarantee-by-asserting-the-absence.md), [A negative test must assert why it failed](../../concepts/a-negative-test-must-assert-why-it-failed.md)

## Footnotes

- Ruff's PT012 counts statements, so one statement with nested calls, such as `check(load(text))`, passes the lint and still has two calls that can raise ([Ruff § PT012](https://docs.astral.sh/ruff/rules/pytest-raises-with-multiple-statements/#what-it-does)). This repo's Ruff config does not select the `PT` rules (`6c3f50b:pyproject.toml:L24`).

## Sources

- [Branch coverage measurement](https://coverage.readthedocs.io/en/latest/branch.html#branch-coverage-measurement), accessed 2026-12-27
- [API reference § pytest.raises](https://docs.pytest.org/en/stable/reference/reference.html#pytest-raises), accessed 2026-12-27
- [Ruff § pytest-raises-with-multiple-statements (PT012): What it does](https://docs.astral.sh/ruff/rules/pytest-raises-with-multiple-statements/#what-it-does), accessed 2026-12-24
- [Ruff § pytest-raises-with-multiple-statements (PT012): Why is this bad?](https://docs.astral.sh/ruff/rules/pytest-raises-with-multiple-statements/#why-is-this-bad), accessed 2026-12-24
