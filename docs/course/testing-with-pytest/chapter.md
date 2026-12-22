# Testing with pytest

The repo's guarantees, that a bad citation never reaches disk and that the hook never blocks a session from ending ([ADR 0015](../../decisions/0015-the-sessionend-hook-fails-open.md)), are claims about code paths that rarely run in normal use. The test suite is where they run every time: 117 test functions in nine files, 200 cases once parametrized, about one second for the whole suite. Changing a model, a CLI or a writer means knowing which tests pin its behavior and how they set up the files, stdin and git history it needs.

## What the topic is made of

pytest finds functions named `test_*`, runs each, and reports any `assert` that fails. Around that:

- **Fixtures** give a test its setup: "a defined, reliable and consistent context for the tests" ([About fixtures § What fixtures are](https://docs.pytest.org/en/stable/explanation/fixtures.html#what-fixtures-are)). pytest ships built-in ones for temporary directories, patching and captured output.
- **Testing a CLI in-process** calls `main(argv)` as a function instead of spawning a process, so a test can assert on its return code and output with no process start-up.
- **Proving a test fails** checks the test itself: a test that cannot fail protects nothing.

The repo pins pytest 9.2.0 in its lock file; the cited docs are pytest's stable docs, 9.x.

## Sections

1. [Fixtures](fixtures.md) (used): built-in fixtures, helpers and parametrize.
2. [Testing a CLI in-process](testing-a-cli-in-process.md) (used)
3. [Proving a test fails](proving-a-test-fails.md) (context)

## Sources

- [About fixtures § What fixtures are](https://docs.pytest.org/en/stable/explanation/fixtures.html#what-fixtures-are), accessed 2026-12-18
