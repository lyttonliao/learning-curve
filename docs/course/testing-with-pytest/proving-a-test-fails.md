# Proving a test fails

## The concept

A passing test proves less than it seems: it proves the code did not trip this assertion. If the assertion could never fail, because it checks the wrong thing, catches the wrong exception, or matches a message too loosely, the test passes on broken code too.

Two ways to check a test:

- **See it fail first.** Write the test before the fix, or break the code on purpose, and watch the test go red. Then make it green. A test never seen failing is unverified.
- **Mutation testing** automates the second half. A tool makes small changes ("mutants") to the code, such as `x = foo(a)` to `x = None`, and runs the tests against each; a mutant that survives, with every test still passing, marks code no test checks. For Python, mutmut does this with pytest: `mutmut run` mutates, `mutmut browse` shows the survivors ([mutmut § Install and run](https://mutmut.readthedocs.io/en/latest/#install-and-run)).

Example: `pytest.raises(ValidationError)` with no `match=` passes for *any* validation error. A test meant for "reversed line range" also passes if the ref fails the format check first. `match="reversed"` makes it fail unless the right rule fired.

The repo does not run mutation testing. Its tests use `match=` on the expected message, as in `pytest.raises(ValidationError, match="reversed")` (`d5c19cd:tests/test_models.py:L154-156`), which narrows each test to the rule it names.

## Sources

- [mutmut § Install and run](https://mutmut.readthedocs.io/en/latest/#install-and-run), accessed 2026-12-18
