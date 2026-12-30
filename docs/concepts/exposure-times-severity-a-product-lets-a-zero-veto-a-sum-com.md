---
title: "Exposure times severity: a product lets a zero veto, a sum compensates"
kind: "tradeoff"
category: "Grading with an LLM"
part: "fundamentals"
importance: 8
rubric: {"usage": {"reason": "`notes` stores importance, `course list` sorts by it and `pytest` checks it: 3 of 17.", "grade": 2}, "gap_cost": {"reason": "Dev sums the grades; a concept that breaks nothing still ranks high and quizzes waste time on it, fixed by one formula and a recompute.", "grade": 2}, "centrality": {"reason": "Opens the section on combining grades.", "grade": 2}, "level": {"reason": "Compensatory sums vs non-compensatory products in a scoring model is scoring methodology.", "grade": 2}}
session_ids: ["6a9fdc9c-0206-4024-852f-2d06e022e086"]
sources: [{"kind": "transcript", "ref": "6a9fdc9c-0206-4024-852f-2d06e022e086:L482-506"}, {"kind": "transcript", "ref": "6a9fdc9c-0206-4024-852f-2d06e022e086:L799-840"}, {"kind": "transcript", "ref": "6a9fdc9c-0206-4024-852f-2d06e022e086:L880-932"}, {"kind": "code", "ref": "6c3f50b:DESIGN.md:L124"}, {"kind": "commit", "ref": "9fba49e"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0077-importance-is-exposure-times-severity.md:L13"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0077-importance-is-exposure-times-severity.md:L19"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0077-importance-is-exposure-times-severity.md:L28"}, {"kind": "code", "ref": "6c3f50b:evals/grader-runs/run3-spec.md:L18"}, {"kind": "code", "ref": "6c3f50b:evals/grader-runs/run3-spec.md:L25"}, {"kind": "code", "ref": "6c3f50b:learning_curve/models.py:L160-163"}, {"kind": "code", "ref": "6c3f50b:tests/test_models.py:L271-292"}]
tags: ["scoring", "expected-loss"]
---

# Exposure times severity: a product lets a zero veto, a sum compensates

## Explanation

A sum is compensatory: a high grade on one dimension makes up for a low one. A product is non-compensatory: any 0 vetoes the rest. Expected loss frames importance as exposure (how often the dev meets it) times severity (`gap_cost`), so a concept that breaks nothing scores 0. Sorting by `gap_cost` first put a 1/3/0 note above a 3/2/2 one. A note with `usage` 0 can still score (0 + 2) x 3 = 6, so the explicit `usage` 0 filter stays.

## Why it came up

Choosing how three grades combine, then a quiz on a note graded 0/3/0.
