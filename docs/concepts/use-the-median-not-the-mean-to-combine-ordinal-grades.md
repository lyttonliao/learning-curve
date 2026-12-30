---
title: "Use the median, not the mean, to combine ordinal grades"
kind: "concept"
category: "Grading with an LLM"
part: "fundamentals"
importance: 1
rubric: {"usage": {"reason": "Context only: grader runs happen outside the 17 entry points.", "grade": 0}, "gap_cost": {"reason": "A mean like 2.67 fails the int grade field at once; switch to the median.", "grade": 1}, "centrality": {"reason": "A detail of combining graders.", "grade": 1}, "level": {"reason": "Median for ordinal grades instead of mean; measurement-scale judgment in combining graders.", "grade": 2}}
session_ids: ["962fc379-f047-46cc-9274-c97f33685019"]
sources: [{"kind": "transcript", "ref": "962fc379-f047-46cc-9274-c97f33685019:L1338-1343"}, {"kind": "transcript", "ref": "962fc379-f047-46cc-9274-c97f33685019:L1381"}, {"kind": "code", "ref": "6c3f50b:DESIGN.md:L128"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0084-resolve-grader-splits-by-the-median-of-three-with-equal-weig.md:L13"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0084-resolve-grader-splits-by-the-median-of-three-with-equal-weig.md:L20"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0084-resolve-grader-splits-by-the-median-of-three-with-equal-weig.md:L28"}, {"kind": "code", "ref": "6c3f50b:evals/grader-runs/README.txt:L9"}, {"kind": "code", "ref": "6c3f50b:evals/grader-runs/README.txt:L13"}, {"kind": "code", "ref": "6c3f50b:evals/grader-runs/run3-spec.md:L20"}]
tags: ["statistics", "graders"]
---

# Use the median, not the mean, to combine ordinal grades

## Explanation

Grades 0-3 are ordered categories, not amounts. A mean can land between grades: (3, 3, 2) gives 2.67, which is no grade. The median always lands on a real grade and ignores one outlier: (1, 3, 2) gives 2. Run 4 took the median of three graders on every note, and 15 notes changed centrality. No grader gets extra weight until it is scored against the dev's own labels; the main session's grades were not blind.

## Why it came up

The dev asked whether the stronger model's or the main session's grades deserve more weight.
