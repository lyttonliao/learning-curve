---
title: "Pass a lookup function in the validation context, not the data"
kind: "concept"
category: "Code design"
part: "fundamentals"
importance: 6
rubric: {"usage": {"reason": "`validate`, `adr`, `notes`, `code refs`, `code drift` and `pytest` pass or fake it: 6 of 17.", "grade": 2}, "gap_cost": {"reason": "A validator that shells out to git itself makes every model test need a repo, and models import I/O; undoing it reworks `models.py` and its tests.", "grade": 2}, "centrality": {"reason": "A detail inside the code-refs section.", "grade": 1}, "level": {"reason": "Dependency injection through a callable is learned shipping testable code.", "grade": 1}}
session_ids: []
sources: [{"kind": "code", "ref": "6c3f50b:learning_curve/code.py:L67-80"}, {"kind": "code", "ref": "6c3f50b:learning_curve/models.py:L83-99"}, {"kind": "code", "ref": "6c3f50b:tests/test_models.py:L159-179"}, {"kind": "code", "ref": "6c3f50b:tests/test_models.py:L159-174"}]
tags: ["dependency-injection", "testability"]
---

# Pass a lookup function in the validation context, not the data

## Explanation

`code_context` puts a `line_count(sha, path)` closure in the context; `check_code_ref_exists` calls it only for the refs a payload cites. Models never import `subprocess`: tests pass `fake_line_count`, which returns 20 for `models.py`, and check the validator with no git repo.

## Why it came up

`Source` must check a code ref against git, but `models.py` stays free of I/O and testable in isolation (it imports no `subprocess`; tests pass `fake_line_count`).
