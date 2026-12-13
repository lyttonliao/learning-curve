---
title: "What you need to know is not where you were weak"
kind: "tradeoff"
category: "Grading with an LLM"
part: "project"
importance: 6
rubric: {"usage": {"reason": "Signals are derived and stored when `notes` writes a note: 1 of 9.", "grade": 1}, "gap_cost": {"reason": "Dev sums signals into importance; a core concept the dev happened to know never reaches a quiz, noticed only when quizzes feel off, then re-scored in code.", "grade": 2}, "centrality": {"reason": "Opens the section on what a grade measures.", "grade": 2}, "level": {"reason": "Separating importance from learning signals is metric design", "grade": 2}}
session_ids: ["03bfbabe-f272-4cb9-9092-6cc7411f5dd5"]
sources: [{"kind": "transcript", "ref": "03bfbabe-f272-4cb9-9092-6cc7411f5dd5:L198-230"}]
tags: ["rubric", "quiz"]
---

# What you need to know is not where you were weak

## Explanation

Importance asks what the dev must know to work on the app; learning signals (corrected, rejected alternative, recurred) record where the dev struggled. Summing them blurs both: the app's core technique, validated structured output, scored 1 because the dev never got it wrong, while `requires-python` scored 3 on signals alone. Keep them as separate fields and combine them in code for quiz priority.

## Why it came up

Re-scoring the spike notes against the dev's own level definitions.
