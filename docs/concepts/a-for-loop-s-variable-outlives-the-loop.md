---
title: "A for loop's variable outlives the loop"
kind: "debug"
category: "Python language"
part: "fundamentals"
importance: 2
rubric: {"usage": {"reason": "`notes` runs `plan_concept`: 1 of 9.", "grade": 1}, "gap_cost": {"reason": "mypy fails on the first run; one rename fixes it.", "grade": 1}, "centrality": {"reason": "A detail of Python scoping.", "grade": 1}, "level": {"reason": "Python's lack of block scope combined with mypy's single-type-per-variable rule is a mid-level gotcha.", "grade": 1}}
session_ids: ["6a9fdc9c-0206-4024-852f-2d06e022e086"]
sources: [{"kind": "transcript", "ref": "6a9fdc9c-0206-4024-852f-2d06e022e086:L266-280"}, {"kind": "transcript", "ref": "6a9fdc9c-0206-4024-852f-2d06e022e086:L328-345"}]
tags: ["scope", "mypy"]
---

# A for loop's variable outlives the loop

## Explanation

A Python `for` loop has no scope of its own: its variable stays bound after the loop, to the last item. In `plan_concept`, a first loop bound `kept` to a `str`; a second loop reused `kept` for `str | None` and `list[Option]`. Python runs it, but mypy fixes a variable's type at its first assignment and rejected the second loop. Fix: a distinct name, `stored`. After the guard loop, `stored` still holds the last tuple's value, the note's stored part.

## Why it came up

Adding the part guard to `plan_concept`, then a quiz on what `stored` holds after the loop.
