---
title: "`next(generator, default)` finds the first match"
kind: "concept"
category: "Python language"
part: "fundamentals"
importance: 0
rubric: {"usage": {"reason": "No entry point uses it now; importance became a formula.", "grade": 0}, "gap_cost": {"reason": "Dev drops the default; an all-no rubric raises `StopIteration` on the first such note, fixed in one line.", "grade": 1}, "centrality": {"reason": "A footnote: idiom AI writes correctly unaided.", "grade": 0}, "level": {"reason": "next(generator, default) for a lazy first match is mid-level Python.", "grade": 1}}
session_ids: ["7bd7994f-d30f-4140-af32-3f6b48e1c894"]
sources: [{"kind": "transcript", "ref": "7bd7994f-d30f-4140-af32-3f6b48e1c894:L104-109"}]
tags: ["python", "generators"]
---

# `next(generator, default)` finds the first match

## Explanation

`next((4 - i for i, a in enumerate(answers) if a.yes), 1)` asks a generator for its first value. The generator is lazy: it stops at the first `yes` and never looks at the rest, which is "first yes wins". The second argument is returned when nothing matches; without it, an all-no input raises `StopIteration`. It does the same as a loop that returns on the first hit and falls back to 1.

## Why it came up

The dev asked what the importance property does and why it uses `next`.
