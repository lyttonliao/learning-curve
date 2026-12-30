---
title: "Keep only one call that can raise inside `pytest.raises`"
kind: "concept"
category: "Testing"
part: "tools"
importance: 4
rubric: {"usage": {"reason": "Only `pytest` runs it: 1 of 17.", "grade": 1}, "gap_cost": {"reason": "A setup helper raises the expected error and the test passes without testing the code; a broken check ships unnoticed.", "grade": 2}, "centrality": {"reason": "A detail inside asserting the right failure.", "grade": 1}, "level": {"reason": "Keep one raising call in pytest.raises so setup errors cannot pass the test; mid-level testing.", "grade": 1}}
session_ids: ["c683d3df-d28b-44ba-8e33-93fbc8982722", "ab791f4a-3336-4b30-b1cf-3b5673dfb643"]
sources: [{"kind": "transcript", "ref": "c683d3df-d28b-44ba-8e33-93fbc8982722:L308-315"}, {"kind": "transcript", "ref": "ab791f4a-3336-4b30-b1cf-3b5673dfb643:L366-391"}, {"kind": "code", "ref": "6c3f50b:tests/test_models.py:L36-40"}, {"kind": "commit", "ref": "0c55e5c"}, {"kind": "code", "ref": "6c3f50b:tests/test_course.py:L62-68"}]
tags: ["pytest"]
---

# Keep only one call that can raise inside `pytest.raises`

## Explanation

SonarQube S5778: if a setup call inside the block raises the expected error, the test passes without reaching the code under test. Pydantic's `ValidationError` subclasses `ValueError`, so a payload that stopped validating would satisfy `pytest.raises(ValueError)`. Arrange the inputs before the `with`, so only the act is inside. Ruff's PT012 flags several statements in the block, not one statement with nested calls.

## Why it came up

Fixing SonarQube warnings on hook tests and the update tests.

## Misconception

Thought S5778 conflicted with parametrizing several cases; it is about how many calls sit inside the `pytest.raises` block.
