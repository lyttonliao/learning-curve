---
title: "Persist a derived value's inputs, not only its output"
kind: "concept"
category: "Code design"
part: "fundamentals"
importance: 9
rubric: {"usage": {"reason": "`notes` writes the rubric into each note: 1 of 9.", "grade": 1}, "gap_cost": {"reason": "Dev stores only the score; changing the formula means re-extracting every session with the LLM, which costs tokens and drifts, a migration of every note.", "grade": 3}, "centrality": {"reason": "Opens the section on what a record must keep.", "grade": 2}, "level": {"reason": "Persist a derived value's inputs so it can be recomputed without re-extraction; data design from ownership.", "grade": 2}}
session_ids: ["ab791f4a-3336-4b30-b1cf-3b5673dfb643", "962fc379-f047-46cc-9274-c97f33685019"]
sources: [{"kind": "transcript", "ref": "ab791f4a-3336-4b30-b1cf-3b5673dfb643:L331-354"}, {"kind": "transcript", "ref": "ab791f4a-3336-4b30-b1cf-3b5673dfb643:L437-445"}, {"kind": "transcript", "ref": "962fc379-f047-46cc-9274-c97f33685019:L393"}, {"kind": "transcript", "ref": "962fc379-f047-46cc-9274-c97f33685019:L1253"}]
tags: ["design", "data"]
---

# Persist a derived value's inputs, not only its output

## Explanation

Notes first stored only `importance: 3`. A 3 says the first yes was mechanism but hides whether pitfall was also yes, so reordering the levels would mean calling the LLM again on every session's digest (re-extracting). Storing the rubric answers keeps the inputs, so a new order is a recompute in code. A stored `importance` line is then a copy that goes stale after an order change; readers must recompute it.

## Why it came up

Seeing what a written note contains, then quizzes on recomputing versus re-extracting; later, a leverage grade computed from a stored dependents list, then centrality as a stored judgment that forced a migration of 55 notes.

## Misconception

Thought re-extracting meant recomputing derived properties; it means calling the LLM again on the session's digest.
