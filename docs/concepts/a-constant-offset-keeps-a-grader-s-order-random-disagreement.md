---
title: "A constant offset keeps a grader's order; random disagreement reorders"
kind: "concept"
category: "Grading with an LLM"
part: "fundamentals"
importance: 1
rubric: {"usage": {"reason": "Context only: grader runs happen outside the 17 entry points.", "grade": 0}, "gap_cost": {"reason": "Dev chases a uniform offset that changes no ranking, or ignores noise that does; seen as soon as two runs are compared.", "grade": 1}, "centrality": {"reason": "A detail of reading grader agreement.", "grade": 1}, "level": {"reason": "Separating grader calibration bias from variance by its effect on ranking is evaluation methodology.", "grade": 2}}
session_ids: ["6a9fdc9c-0206-4024-852f-2d06e022e086"]
sources: [{"kind": "transcript", "ref": "6a9fdc9c-0206-4024-852f-2d06e022e086:L1159-1172"}, {"kind": "code", "ref": "6c3f50b:evals/grader-runs/README.txt:L13"}, {"kind": "code", "ref": "6c3f50b:evals/grader-runs/run1-opus.txt:L1-21"}, {"kind": "code", "ref": "6c3f50b:evals/grader-runs/run1-sonnet.txt:L1-21"}]
tags: ["bias", "variance"]
---

# A constant offset keeps a grader's order; random disagreement reorders

## Explanation

Opus graded `usage` about a point higher than Sonnet on the same notes. A constant offset is calibration bias: it shifts every score one way, so the order inside one grader's batch survives. Random disagreement is variance: it reorders notes, and each case needs its own diagnosis. Here the variance came from three sources: a different counting unit, a different imagined failure, and a different meaning of "builds on".

## Why it came up

A quiz on why one grader's offset hurts a ranking less than random disagreement.
