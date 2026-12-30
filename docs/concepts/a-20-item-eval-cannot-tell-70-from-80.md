---
title: "A 20-item eval cannot tell 70% from 80%"
kind: "concept"
category: "Grading with an LLM"
part: "fundamentals"
importance: 2
rubric: {"usage": {"reason": "Context only: evals run by hand outside the 17 entry points.", "grade": 0}, "gap_cost": {"reason": "Dev reads 75% vs 70% on 20 notes as a real change and tunes the rubric on noise; caught when a larger set disagrees.", "grade": 2}, "centrality": {"reason": "A detail of sizing a golden set.", "grade": 1}, "level": {"reason": "Sizing an eval set by binomial margin and non-independent pairs is evaluation methodology.", "grade": 2}}
session_ids: ["6a9fdc9c-0206-4024-852f-2d06e022e086"]
sources: [{"kind": "transcript", "ref": "6a9fdc9c-0206-4024-852f-2d06e022e086:L1167-1172"}, {"kind": "code", "ref": "6c3f50b:DESIGN.md:L135"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0067-keep-the-tightened-yes-no-rubric-at-71-and-defer-a-separate.md:L14"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0068-score-the-golden-check-only-on-the-12-notes-not-used-as-skil.md:L26"}, {"kind": "code", "ref": "6c3f50b:evals/grader-runs/README.txt:L11"}, {"kind": "code", "ref": "6c3f50b:evals/holdout-601fbf50.json:L4-6"}]
tags: ["evals", "statistics"]
---

# A 20-item eval cannot tell 70% from 80%

## Explanation

For an agreement rate p over n items, the 95% margin is about ±2·√(p(1−p)/n). At p = 75%, 20 notes give ±19%, 50 give ±12% and 100 give ±9%. Twenty notes make 190 pairs, but the pairs share notes, so they add less precision than 190 independent items. Coverage matters too: a hold-out with no `gap_cost` 3 cannot show whether graders use 3. Size a golden set by the precision you need, stratified across parts and grade levels.

## Why it came up

The dev asked how big a golden set should be.
