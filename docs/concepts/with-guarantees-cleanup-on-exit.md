---
title: "`with` guarantees cleanup on exit"
kind: "concept"
category: "Python language"
part: "fundamentals"
importance: 4
rubric: {"usage": {"reason": "Files are opened with `with` in `adr`, `notes`, `course init`, `course session-end` and `transcript`: 5 of 12, under half.", "grade": 2}, "gap_cost": {"reason": "Dev opens a file without `with`; an exception leaves it unclosed, rarely visible in a short CLI, fixed when spotted in review.", "grade": 1}, "centrality": {"reason": "Opens the section on resource cleanup.", "grade": 2}, "level": {"reason": "with guarantees cleanup; beginner Python.", "grade": 0}}
session_ids: ["f75bdf11-09f0-4a05-a974-ea9414f29c3e"]
sources: [{"kind": "transcript", "ref": "f75bdf11-09f0-4a05-a974-ea9414f29c3e:L801"}]
tags: ["python"]
---

# `with` guarantees cleanup on exit

## Explanation

`with` calls the context manager's `__enter__` on entry and `__exit__` on exit, even when the block raises. `with path.open("x") as f:` closes the file whatever happens. `with pytest.raises(FileExistsError):` gets the exception in `__exit__`, swallows it if the type matches, and fails the test if nothing or a different type was raised.

## Why it came up

The dev asked what `with` does in the code and tests.
