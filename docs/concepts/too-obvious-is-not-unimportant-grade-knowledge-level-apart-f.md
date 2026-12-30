---
title: "Too obvious is not unimportant: grade knowledge level apart from importance"
kind: "concept"
category: "Grading with an LLM"
part: "fundamentals"
importance: 2
rubric: {"usage": {"reason": "Context only: no entry point reads evals/; grader runs happen by hand (0 of 17).", "grade": 0}, "gap_cost": {"reason": "Dev scores the rubric against a rank that folds in \"too obvious\"; the rubric is tuned to demote basics that still matter, and quiz order stays wrong until a level grade is added and every note regraded.", "grade": 2}, "centrality": {"reason": "A detail inside the section on what a grade measures.", "grade": 1}, "level": {"reason": "Separating two constructs a human reference label mixes (construct validity) is evaluation methodology.", "grade": 2}}
session_ids: []
sources: [{"kind": "code", "ref": "6c3f50b:evals/holdout-601fbf50.json:L3-6"}, {"kind": "code", "ref": "6c3f50b:evals/grader-runs/README.txt:L11"}, {"kind": "code", "ref": "6c3f50b:evals/grader-runs/README.txt:L13"}, {"kind": "code", "ref": "6c3f50b:evals/grader-runs/run6-spec.md:L11"}, {"kind": "commit", "ref": "0cc22f7"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0085-grade-a-knowledge-level-per-note-the-user-s-chosen-level-rou.md:L14"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0085-grade-a-knowledge-level-per-note-the-user-s-chosen-level-rou.md:L23"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0086-pick-whole-categories-or-single-notes-inside-them-before-a-c.md:L20"}, {"kind": "code", "ref": "6c3f50b:learning_curve/course.py:L87"}]
tags: ["evals", "rubric"]
---

# Too obvious is not unimportant: grade knowledge level apart from importance

## Explanation

In the hold-out the dev ranked "A negative test must assert why it failed" last, not as unimportant but as below the target reader's knowledge bar. A rank that mixes importance with familiarity cannot score an importance rubric: with that note in, the extractor scored 68% and the grader median 59%; without it, 88% and 75%. The fix splits the construct: importance keeps its grades, and a separate `level` grade, 0 beginner to 3 staff+, lets the reader's chosen level route each note.

## Why it came up

The hold-out excludes that note from scoring with the reason, the README reports both scores, and run 6 then grades `level` for all 143 notes.
