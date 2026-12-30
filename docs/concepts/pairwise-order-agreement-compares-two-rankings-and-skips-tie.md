---
title: "Pairwise order agreement compares two rankings and skips ties"
kind: "concept"
category: "Grading with an LLM"
part: "fundamentals"
importance: 1
rubric: {"usage": {"reason": "Context only: grader runs happen outside the 17 entry points.", "grade": 0}, "gap_cost": {"reason": "Dev reads exact-grade agreement as ranking agreement; a recount fixes it.", "grade": 1}, "centrality": {"reason": "A detail of reading grader agreement.", "grade": 1}, "level": {"reason": "Pairwise order agreement with ties skipped is a rank-agreement evaluation method.", "grade": 2}}
session_ids: ["962fc379-f047-46cc-9274-c97f33685019"]
sources: [{"kind": "transcript", "ref": "962fc379-f047-46cc-9274-c97f33685019:L1346-1351"}, {"kind": "code", "ref": "6c3f50b:evals/grader-runs/README.txt:L4-7"}, {"kind": "code", "ref": "6c3f50b:evals/grader-runs/README.txt:L9"}]
tags: ["evals", "ranking"]
---

# Pairwise order agreement compares two rankings and skips ties

## Explanation

Take every pair of notes and ask each grader which ranks higher; count the pairs where both pick the same note. A pair is skipped when either grader tied the two, since a tie names no winner: main session vs Opus counted 870 of 1,485 pairs, and 816 agreed, 94%. It matters most because importance only orders notes for quizzes, so graders that order alike are interchangeable even when exact grades differ.

## Why it came up

The dev asked how to read the run 4 agreement table.
