# Testing with pytest

A test suite earns its keep on the paths normal use rarely runs: the bad citation that must never reach disk, the hook that must never block a session from ending ([ADR 0015](../../decisions/0015-the-sessionend-hook-fails-open.md)). This chapter is about writing tests that run those paths every time and turn red when they break.

## The model

pytest breaks a test into four steps ([Anatomy of a test](https://docs.pytest.org/en/stable/explanation/anatomy.html#anatomy-of-a-test)): *arrange* the world the code runs in, *act* with the one call under test, *assert* on what it left behind, then *clean up*. Arrange covers two things: what the test sets up, and what it inherits from the machine unless it replaces it. A test catches a bug only when the buggy code, on the test's inputs, leaves a result the assert rejects. Every section is one step, or that condition.

| Part of the model | Question | Section |
|---|---|---|
| Arrange and clean up | How does a test get its setup, and lose it after? | Fixtures |
| What arrange inherits | What does the test read that it never set? | Isolating the environment |
| Act | How does a test call a CLI without a process? | Testing a CLI in-process |
| Inputs that tell code apart | Would broken code give a different result? | Designing test inputs |
| An assert that can fail | Does the test turn red when the code breaks? | Proving a test fails |

The suite at `6c3f50b` holds 140 test functions in ten files; none spawns a CLI. Changing a model, a CLI or a writer means knowing which tests pin it and how they build the files, stdin and git history it reads.

## Sections

1. [Fixtures](fixtures.md) (used): arrange and clean up.
2. [Isolating the environment](isolating-the-environment.md) (used): what arrange inherits.
3. [Testing a CLI in-process](testing-a-cli-in-process.md) (used): act.
4. [Designing test inputs](designing-test-inputs.md) (used): inputs that tell code apart.
5. [Proving a test fails](proving-a-test-fails.md) (context): an assert that can fail.

The repo pins pytest 9.2.0 in its lock file; the cited docs are pytest's stable docs, 9.x.

## Sources

- [Anatomy of a test](https://docs.pytest.org/en/stable/explanation/anatomy.html#anatomy-of-a-test), accessed 2026-12-24
