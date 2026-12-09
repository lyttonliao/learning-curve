---
title: "`bool` is a subclass of `int`"
kind: "concept"
category: "Python language"
part: "fundamentals"
importance: 0
rubric: {"usage": {"reason": "The `run` test helper uses it: `pytest`, 1 of 9.", "grade": 1}, "gap_cost": {"reason": "Dev misreads `* check` as a no-op trick; nothing breaks, the helper works either way.", "grade": 0}, "centrality": {"reason": "A footnote: AI writes it right unaided.", "grade": 0}, "level": {"reason": "bool subclassing int is a Python gotcha learned in practice.", "grade": 1}}
session_ids: ["9b32ddf7-040f-498f-b40c-713ee06a51dd"]
sources: [{"kind": "transcript", "ref": "9b32ddf7-040f-498f-b40c-713ee06a51dd:L214"}, {"kind": "transcript", "ref": "9b32ddf7-040f-498f-b40c-713ee06a51dd:L261-286"}]
tags: ["python"]
---

# `bool` is a subclass of `int`

## Explanation

`isinstance(True, int)` is `True`: `True == 1`, `False == 0`. So `["--check"] * check` is `["--check"]` when `check` is `True` and `[]` when `False`, which lets a test helper append a flag only when asked. The same fact is why Pydantic in lax mode accepts `true` for an `int` field.

## Why it came up

Quiz on the `run` test helper's `["--check"] * check`.

## Misconception

Thought it works because adding an empty list is a no-op; it works because `bool` subclasses `int`, so the list is multiplied by 1 or 0.
