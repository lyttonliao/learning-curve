---
title: "Grade importance by what the app needs; track struggles as separate signals"
kind: "tradeoff"
category: "Grading with an LLM"
part: "project"
importance: 6
rubric: {"usage": {"reason": "Signals are derived and stored when `notes` writes a note: 1 of 17.", "grade": 1}, "gap_cost": {"reason": "Dev sums signals into importance; a core concept the dev happened to know never reaches a quiz, noticed only when quizzes feel off, then re-scored in code.", "grade": 2}, "centrality": {"reason": "Opens the section on what a grade measures.", "grade": 2}, "level": {"reason": "Separating importance from learning signals is metric design", "grade": 2}}
session_ids: ["03bfbabe-f272-4cb9-9092-6cc7411f5dd5"]
sources: [{"kind": "transcript", "ref": "03bfbabe-f272-4cb9-9092-6cc7411f5dd5:L198-230"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0037-keep-learning-signals-separate-from-importance.md:L13-18"}, {"kind": "code", "ref": "6c3f50b:DESIGN.md:L111"}]
tags: ["rubric", "quiz"]
---

# Grade importance by what the app needs; track struggles as separate signals

## Explanation

Importance asks what a reader must know to work on this app, graded against the app: `usage` (how many parts depend on it), `gap_cost` (what breaks without it, and how late that is found), `centrality` (opens a section or is a detail in one). Where the dev struggled is separate: the `corrected` and `recurred` signals, derived in code. Summing the two scored the app's core technique, validated structured output, 1 because the dev never got it wrong, and `requires-python` 3 on signals alone. Combine them only in code, for quiz priority.

## Why it came up

Re-scoring the spike notes against the dev's own level definitions.
