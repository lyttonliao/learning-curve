---
title: "Same-typed arguments hide bugs from mypy"
kind: "debug"
category: "Testing"
part: "fundamentals"
importance: 8
rubric: {"usage": {"reason": "`course done` hit the bug; the test runs in `pytest`: 2 of 9.", "grade": 2}, "gap_cost": {"reason": "`done` empties the queue on its first real use; pending sessions are lost from the queue until rebuilt from the copied transcripts.", "grade": 2}, "centrality": {"reason": "Opens the section on what type checks cannot catch.", "grade": 2}, "level": {"reason": "Type checkers cannot catch swapped same-typed arguments; tests must.", "grade": 1}}
session_ids: ["c683d3df-d28b-44ba-8e33-93fbc8982722"]
sources: [{"kind": "transcript", "ref": "c683d3df-d28b-44ba-8e33-93fbc8982722:L210"}, {"kind": "transcript", "ref": "c683d3df-d28b-44ba-8e33-93fbc8982722:L299"}]
tags: ["mypy", "testing"]
---

# Same-typed arguments hide bugs from mypy

## Explanation

`done` called `_read_queue(root)` instead of `_read_queue(queue)`. Both are `Path`, so mypy passed; `root` is a directory, `is_file()` was false, and `done` rewrote the queue empty, wiping every pending session. A test of `done` on a non-empty queue catches it; putting the bug back and watching the test fail (a mutation check) proves the test works.

## Why it came up

Code review while addressing SonarQube warnings.
