---
title: "`main(argv) -> int` makes a CLI testable in-process"
kind: "concept"
category: "Building CLIs"
part: "fundamentals"
importance: 5
rubric: {"usage": {"reason": "Every CLI module uses the pattern: 8 of 9 entry points (all but `pytest`).", "grade": 3}, "gap_cost": {"reason": "Dev calls `sys.exit` inside `main`; failure tests crash on `SystemExit` the first time they run, fixed by returning the code.", "grade": 1}, "centrality": {"reason": "Opens the section on separating I/O from logic for tests.", "grade": 2}}
session_ids: ["601fbf50-9f56-497a-9cce-540b484246a6"]
sources: [{"kind": "transcript", "ref": "601fbf50-9f56-497a-9cce-540b484246a6:L107"}, {"kind": "transcript", "ref": "601fbf50-9f56-497a-9cce-540b484246a6:L166-171"}, {"kind": "transcript", "ref": "601fbf50-9f56-497a-9cce-540b484246a6:L480-486"}]
tags: ["cli", "testing"]
---

# `main(argv) -> int` makes a CLI testable in-process

## Explanation

`main` takes its arguments as a parameter and returns an exit code; only the `__main__` block calls `sys.exit(main(sys.argv[1:]))`. A test calls `main([...])` and asserts the return value. If `main` called `sys.exit(1)` itself, the test would need `with pytest.raises(SystemExit) as exc` and `exc.value.code == 1`.

## Why it came up

Designing the `validate` CLI and quizzing how to test its failure case.

## Misconception

Thought a test of the failure case would check whether `main` was called with arguments; it checks the exit code, which `sys.exit` would turn into a `SystemExit`.
