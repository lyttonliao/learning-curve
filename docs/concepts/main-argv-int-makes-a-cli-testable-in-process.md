---
title: "`main(argv) -> int` makes a CLI testable in-process"
kind: "concept"
category: "Building CLIs"
part: "fundamentals"
importance: 5
rubric: {"usage": {"reason": "Every CLI module uses the pattern: 16 of 17 (every entry point but `pytest`).", "grade": 3}, "gap_cost": {"reason": "Dev calls `sys.exit` inside `main`; failure tests crash on `SystemExit` the first time they run, fixed by returning the code.", "grade": 1}, "centrality": {"reason": "Opens the section on separating I/O from logic for tests.", "grade": 2}, "level": {"reason": "main(argv) returning an exit code for in-process tests is a mid-level CLI pattern.", "grade": 1}}
session_ids: ["601fbf50-9f56-497a-9cce-540b484246a6", "4682a595-84cb-4f90-a56b-3b3f76b4ff1c"]
sources: [{"kind": "transcript", "ref": "601fbf50-9f56-497a-9cce-540b484246a6:L107"}, {"kind": "transcript", "ref": "601fbf50-9f56-497a-9cce-540b484246a6:L166-171"}, {"kind": "transcript", "ref": "601fbf50-9f56-497a-9cce-540b484246a6:L480-486"}, {"kind": "transcript", "ref": "4682a595-84cb-4f90-a56b-3b3f76b4ff1c:L111"}, {"kind": "transcript", "ref": "4682a595-84cb-4f90-a56b-3b3f76b4ff1c:L116-140"}, {"kind": "code", "ref": "6c3f50b:learning_curve/code.py:L232-236"}, {"kind": "code", "ref": "6c3f50b:learning_curve/code.py:L291-292"}, {"kind": "code", "ref": "6c3f50b:tests/test_code.py:L73-80"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0004-cli-entry-points-return-an-exit-code-only-main-exits.md:L17-18"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0004-cli-entry-points-return-an-exit-code-only-main-exits.md:L26"}, {"kind": "code", "ref": "6c3f50b:learning_curve/validate.py:L32-37"}, {"kind": "code", "ref": "6c3f50b:learning_curve/validate.py:L58-59"}, {"kind": "code", "ref": "6c3f50b:learning_curve/transcript.py:L73-86"}, {"kind": "code", "ref": "6c3f50b:learning_curve/course.py:L217-251"}, {"kind": "code", "ref": "6c3f50b:learning_curve/course.py:L272-273"}, {"kind": "code", "ref": "6c3f50b:tests/test_course.py:L241-247"}, {"kind": "commit", "ref": "ad5859f"}]
tags: ["cli", "testing"]
---

# `main(argv) -> int` makes a CLI testable in-process

## Explanation

`main` takes its arguments as a parameter and returns an exit code; only the `__main__` block calls `sys.exit(main(sys.argv[1:]))`. A test calls `main([...])` and asserts the return value. The guard runs `main` only when the module is the entry point, so `from learning_curve.transcript import digest` has no side effects. If `main` called `sys.exit(1)`, the test would need `pytest.raises(SystemExit)`.

## Why it came up

Designing the `validate` CLI, and a quiz on the transcript CLI's entry point.

## Misconception

Thought a test of the failure case would check whether `main` was called with arguments; it checks the exit code, which `sys.exit` would turn into a `SystemExit`.
