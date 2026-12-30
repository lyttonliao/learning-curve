---
title: "Monkeypatch a module constant or `PATH` to reach a hard-to-produce branch"
kind: "concept"
category: "Testing"
part: "tools"
importance: 2
rubric: {"usage": {"reason": "Only `pytest`: 1 of 17.", "grade": 1}, "gap_cost": {"reason": "The missing-git branch goes untested and crashes with a traceback on a user's machine, as commit 53ced65 fixed; one handler and a test.", "grade": 1}, "centrality": {"reason": "A detail inside the section on test fixtures.", "grade": 1}, "level": {"reason": "Patching where a name is looked up, not where it is defined, is a mocking gotcha experience does not reliably teach.", "grade": 1}}
session_ids: []
sources: [{"kind": "code", "ref": "6c3f50b:tests/test_code.py:L66-70"}, {"kind": "code", "ref": "6c3f50b:tests/test_code.py:L147-151"}, {"kind": "code", "ref": "6c3f50b:tests/test_code.py:L236-249"}]
tags: ["pytest", "fixtures", "mocking"]
---

# Monkeypatch a module constant or `PATH` to reach a hard-to-produce branch

## Explanation

Some branches need inputs costly or impossible to make in a test: output over 100,000 characters, a machine with no git. `monkeypatch.setattr(code, "_MAX_CHARS", 20)` shrinks the cap for one test, so a 10-line file trips it; it works because `files` looks up the module global at call time, and a copy imported elsewhere with `from code import _MAX_CHARS` would not change. `monkeypatch.setenv("PATH", "")` hides every executable, so running `git` raises `FileNotFoundError`. Both are undone after the test.

## Why it came up

The cap, paging and missing-git tests each need a condition the test machine does not have.
