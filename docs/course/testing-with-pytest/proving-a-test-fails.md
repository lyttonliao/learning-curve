# Proving a test fails

## The concept

A green test says the code did not trip this assert. It does not say the assert could have tripped: a test that checks the wrong thing passes on broken code too.

A test is worth the set of bugs that turn it red, and that set is invisible until one of them exists. The only direct check is to make one: break the code the test guards, run the test, and watch it fail. A test for "a reversed line range is rejected", with a typo in its input:

```
def test_reversed_any_error():
    with pytest.raises(ValueError):
        parse("L9-L2")  # typo: second L makes it fail the format check
```

```
test_refs.py::test_reversed_any_error PASSED
```

The test passed, but `parse` raised because `L9-L2` is not a line range at all; the reversed check never ran. Deleting that check would leave this test green.

**Break the code on purpose, then restore it.** Remove or revert the line a test guards, such as the fix it was written for, and run the test. With the reversed check in `parse` replaced by `if False:`, a correct test turns red:

```
def test_reversed():
    with pytest.raises(ValueError, match="reversed"):
        parse("L9-2")
```

```
E   Failed: DID NOT RAISE ValueError
```

A test never seen failing is unverified. Mutation testing automates this loop: a tool such as mutmut makes many small changes to the code and reports each one no test catches ([mutmut § Install and run](https://mutmut.readthedocs.io/en/latest/#install-and-run)).

**Assert why it failed, not only that it did.** `pytest.raises(ValueError)` accepts any `ValueError`, which is how the typo test passed. `match=` also checks the message ([How to write and report assertions § Matching exception messages](https://docs.pytest.org/en/stable/how-to/assert.html#matching-exception-messages)), and on the typo input it fails, naming the rule that did fire:

```
E   AssertionError: Regex pattern did not match.
      Expected regex: 'reversed'
      Actual message: "'L9-L2' is not a line range (want L<n>-<m>)"
```

For a validation error, asserting the field it names, its `loc`, does the same job.

**`match` is a regular expression, searched for in the message.** pytest runs `re.search(match, str(error))`, so a fragment is enough, and regex characters in it change its meaning. The message `a range needs 1+ lines` does not match `match="1+ lines"`, where `1+` means "one or more 1s":

```
E   AssertionError: Regex pattern did not match.
      Expected regex: '1+ lines'
      Actual message: 'a range needs 1+ lines'
```

`match=re.escape("1+ lines")` matches.

**A rejection test needs a passing twin.** With only tests that expect an error, a validator that rejects every input passes all of them. Build each bad case from one passing payload, `{**GOOD, "title": " "}`, so it differs in one field, and keep a test that `GOOD` itself is accepted.

This repo writes the check into a test's docstring when it was done: `"""Fails only if the CLI passes context: without it the marker check is skipped."""` (`6c3f50b:tests/test_notes.py:L45`). Its recorded miss: with the `except` clauses in `notes` swapped, all 129 tests of the time still passed, because none drove a `ValueError` from the write through the CLI. The write loop now catches it as `note_conflict` (`6c3f50b:learning_curve/notes.py:L71-73`, commit `9ebd6a9`).

## Sources

- [mutmut § Install and run](https://mutmut.readthedocs.io/en/latest/#install-and-run), accessed 2026-12-18
- [How to write and report assertions in tests § Matching exception messages](https://docs.pytest.org/en/stable/how-to/assert.html#matching-exception-messages), accessed 2026-12-24
