---
title: "Take reference labels blind, and log any change made after seeing grades"
kind: "concept"
category: "Grading with an LLM"
part: "fundamentals"
importance: 2
rubric: {"usage": {"reason": "Context only: no entry point reads evals/; grader runs happen by hand (0 of 17).", "grade": 0}, "gap_cost": {"reason": "Dev quietly edits reference labels toward the graders' answers; agreement reads higher than it is, the level rubric is trusted, and every note's level stays miscalibrated until a fresh blind set disagrees.", "grade": 2}, "centrality": {"reason": "A detail inside the section on testing a grader honestly.", "grade": 1}, "level": {"reason": "Keeping reference labels independent of the system under test, and disclosing post-hoc changes, is evaluation methodology.", "grade": 2}}
session_ids: []
sources: [{"kind": "code", "ref": "6c3f50b:evals/grader-runs/run6-dev.json:L1-7"}, {"kind": "code", "ref": "6c3f50b:evals/grader-runs/run6-dev.json:L30-38"}, {"kind": "code", "ref": "6c3f50b:evals/grader-runs/README.txt:L13"}, {"kind": "commit", "ref": "ed869ee"}]
tags: ["evals", "leakage"]
---

# Take reference labels blind, and log any change made after seeing grades

## Explanation

The dev labeled 20 notes' `level` before any run 6 grade existed, and `run6-dev.json` records when in `labeled_blind`. A reference label edited after seeing the graders' output is no longer independent: it drifts toward them and inflates agreement. A label that was truly misread is fixed but logged: note 81 moved from 2 to 0 after the graders gave 0, 0, 0, recorded in `corrections` with date and reason, and the README reports both scores, 12/18 exact before and 13/18 after.

## Why it came up

`run6-dev.json` stores the dev's blind labels, when they were taken, and a `corrections` list, and the README scores grader agreement before and after the one correction.
