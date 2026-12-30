---
title: "Persist a derived value's inputs, not only its output"
kind: "concept"
category: "Code design"
part: "fundamentals"
importance: 12
rubric: {"usage": {"reason": "`notes` writes the rubric into each note and `course list` recomputes importance from it: 2 of 17.", "grade": 2}, "gap_cost": {"reason": "Dev stores only the score; changing the formula means re-extracting every session with the LLM, which costs tokens and drifts, a migration of every note.", "grade": 3}, "centrality": {"reason": "Opens the section on what a record must keep.", "grade": 2}, "level": {"reason": "Persist a derived value's inputs so it can be recomputed without re-extraction; data design from ownership.", "grade": 2}}
session_ids: ["ab791f4a-3336-4b30-b1cf-3b5673dfb643", "962fc379-f047-46cc-9274-c97f33685019"]
sources: [{"kind": "transcript", "ref": "ab791f4a-3336-4b30-b1cf-3b5673dfb643:L331-354"}, {"kind": "transcript", "ref": "ab791f4a-3336-4b30-b1cf-3b5673dfb643:L437-445"}, {"kind": "transcript", "ref": "962fc379-f047-46cc-9274-c97f33685019:L393"}, {"kind": "transcript", "ref": "962fc379-f047-46cc-9274-c97f33685019:L1253"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0046-store-the-rubric-answers-in-the-note-keeping-importance-as-a.md:L13-19"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0046-store-the-rubric-answers-in-the-note-keeping-importance-as-a.md:L27"}, {"kind": "code", "ref": "6c3f50b:learning_curve/concept.py:L18-19"}, {"kind": "commit", "ref": "b229d61"}, {"kind": "commit", "ref": "04fb05b"}]
tags: ["design", "data"]
---

# Persist a derived value's inputs, not only its output

## Explanation

Notes first stored only `importance: 3`. A 3 says the first yes was mechanism but hides whether pitfall was also yes, so reordering the levels would mean calling the LLM again on every session's digest (re-extracting). Storing the rubric answers keeps the inputs, so a new order is a recompute in code. A stored `importance` line is then a copy that goes stale after an order change; readers must recompute it.

## Why it came up

Seeing what a written note contains, then quizzes on recomputing versus re-extracting; later, a leverage grade computed from a stored dependents list, then centrality as a stored judgment that forced a migration of 55 notes.

## Misconception

Thought re-extracting meant recomputing derived properties; it means calling the LLM again on the session's digest.
