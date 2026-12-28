# Proving a test fails

## The concept

A green test says the code did not trip this assert. It does not say the assert could have tripped: a test that checks the wrong thing passes on broken code too.

### What proving a test is

A test is worth the set of bugs that turn it red, and that set is invisible until one of them exists. The only direct check is to make one, in four stages:

1. **Break.** Change the line the test guards: delete a check, flip a `<` to `<=`, revert the fix the test was written for.
2. **Run** the test against the broken code.
3. **Read the failure.** It should be red, and for the reason the test names, not some other.
4. **Restore** the code.

A test for "a reversed line range is rejected", run with the reversed check in `parse` switched off:

```
def test_reversed():
    with pytest.raises(ValueError, match="reversed"):
        parse("L9-2")
```

```
test_refs.py::test_reversed FAILED
E       Failed: DID NOT RAISE ValueError
```

Red, for the right reason: with the check gone, nothing raised. Restored, it passes. Now the same check, with a typo in the test's input and no `match`:

```
def test_reversed_any_error():
    with pytest.raises(ValueError):
        parse("L9-L2")  # typo: second L makes it fail the format check
```

```
test_refs.py::test_reversed_any_error PASSED
```

It passed with the check switched off, as it does with the check on: `parse` raised because `L9-L2` is not a line range at all, and the reversed check never ran. Deleting that check would leave this test green. A test never seen failing is unverified.

**What a green run and coverage do not show.** A passing suite and full coverage both say the code ran without tripping an assert (see [Designing test inputs](designing-test-inputs.md)). Mutation testing automates the break-and-run loop: a tool such as mutmut makes many small changes, for example `<` to `<=` or a constant plus 1 ([mutmut § Example mutations](https://mutmut.readthedocs.io/en/latest/#example-mutations)), runs the tests on each, and reports as "survived" every change no test caught ([mutmut § Install and run](https://mutmut.readthedocs.io/en/latest/#install-and-run)).

### Rules

**Assert why it failed, not only that it did (read the failure).** `pytest.raises(ValueError)` accepts any `ValueError`, which is how the typo test passed. `match=` also checks the message ([How to write and report assertions § Matching exception messages](https://docs.pytest.org/en/stable/how-to/assert.html#matching-exception-messages)), and on the typo input it fails, naming the rule that did fire:

```
E       AssertionError: Regex pattern did not match.
E         Expected regex: 'reversed'
E         Actual message: "'L9-L2' is not a line range (want L<n>-<m>)"
```

For a validation error, asserting the field it names, its `loc`, does the same job.

**`match` is a regular expression, searched for in the message (read the failure).** pytest tests it against the exception's text with `re.search` ([API reference § pytest.raises](https://docs.pytest.org/en/stable/reference/reference.html#pytest-raises)), so a fragment is enough, and regex characters in it change its meaning. The message `a range needs 1+ lines` does not match `match="1+ lines"`, where `1+` means "one or more 1s":

```
E       AssertionError: Regex pattern did not match.
E         Expected regex: '1+ lines'
E         Actual message: 'a range needs 1+ lines'
```

`match=re.escape("1+ lines")` matches.

**A rejection test needs a passing twin (break).** The simplest broken validator rejects everything, and it passes every test that expects an error. Build each bad case from one passing payload, `{**GOOD, "title": " "}`, so it differs in one field, and keep a test that `GOOD` itself is accepted. Against a `check` that always raises:

```
test_twin.py::test_blank_title_rejected PASSED
test_twin.py::test_good_accepted FAILED
E       ValueError: blank title
```

Only the twin noticed.

## Footnotes

- This repo writes the check into a test's docstring when it was done: `"""Fails only if the CLI passes context: without it the marker check is skipped."""` (`6c3f50b:tests/test_notes.py:L45`).
- Its recorded miss: no test drove a `ValueError` from the write through the CLI, so one escaped as a traceback. The write loop now catches it as `note_conflict` (`6c3f50b:learning_curve/notes.py:L71-73`, commit `9ebd6a9`).

## Sources

- [mutmut § Install and run](https://mutmut.readthedocs.io/en/latest/#install-and-run), accessed 2026-12-27
- [mutmut § Example mutations](https://mutmut.readthedocs.io/en/latest/#example-mutations), accessed 2026-12-27
- [How to write and report assertions in tests § Matching exception messages](https://docs.pytest.org/en/stable/how-to/assert.html#matching-exception-messages), accessed 2026-12-24
- [API reference § pytest.raises](https://docs.pytest.org/en/stable/reference/reference.html#pytest-raises), accessed 2026-12-27
