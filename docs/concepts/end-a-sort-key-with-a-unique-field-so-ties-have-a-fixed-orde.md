---
title: "End a sort key with a unique field so ties have a fixed order"
kind: "concept"
category: "Code design"
part: "fundamentals"
importance: 3
rubric: {"usage": {"reason": "`course list` builds the sorted rows; `check` and `uncheck` print them: 3 of 17.", "grade": 2}, "gap_cost": {"reason": "Dev sorts by importance only; tied notes reorder between machines and the reader loses their place, fixed by adding keys.", "grade": 1}, "centrality": {"reason": "A detail inside the section on listing notes.", "grade": 1}, "level": {"reason": "A tiebreak key for a deterministic order is learned on the job.", "grade": 1}}
session_ids: []
sources: [{"kind": "code", "ref": "6c3f50b:docs/decisions/0088-break-importance-ties-by-higher-gap-cost-then-slug.md:L14"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0088-break-importance-ties-by-higher-gap-cost-then-slug.md:L18"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0088-break-importance-ties-by-higher-gap-cost-then-slug.md:L28"}, {"kind": "code", "ref": "6c3f50b:learning_curve/course.py:L85-86"}, {"kind": "code", "ref": "6c3f50b:learning_curve/course.py:L90"}]
tags: ["sorting", "determinism"]
---

# End a sort key with a unique field so ties have a fixed order

## Explanation

`course list` sorts notes by part, category, highest importance, then higher `gap_cost`, then slug. Without the last keys, tied notes keep the order `glob` returned them in, which the filesystem decides and can change. Slug is unique, so the key is a total order and every run prints the same list. Ties are common: 90 of 143 notes share their importance with another note in the same group, so the tiebreakers set most of the order. Negating a number sorts it highest first.

## Why it came up

Choosing the order of the selection list, where most notes tie on importance (ADR 0088).
