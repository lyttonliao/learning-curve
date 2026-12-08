---
title: "Agreement measures accuracy; drift measures reliability"
kind: "concept"
category: "Grading with an LLM"
part: "fundamentals"
importance: 4
rubric: {"usage": {"reason": "Context only: the check runs by hand outside the 9 entry points.", "grade": 0}, "gap_cost": {"reason": "Dev measures one run's agreement only; an unreliable rubric passes, quiz selection becomes noise, and every grade is re-extracted once noticed.", "grade": 2}, "centrality": {"reason": "Opens the section on measuring a grader.", "grade": 2}}
session_ids: ["4c397b59-1599-4c59-a9a0-25bdc88630ac"]
sources: [{"kind": "transcript", "ref": "4c397b59-1599-4c59-a9a0-25bdc88630ac:L271-298"}, {"kind": "transcript", "ref": "4c397b59-1599-4c59-a9a0-25bdc88630ac:L330-338"}]
tags: ["evals", "reliability"]
---

# Agreement measures accuracy; drift measures reliability

## Explanation

Agreement with a golden set asks whether the rubric hits the right level; drift between two runs on the same session asks whether it gives the same answer twice. They fail separately: 13 of 15 agreement with 5 drifting notes fails the check, because a third of the levels flip between runs, so 13 of 15 is one lucky sample. Drift counts levels, not answers: a flipped answer that leaves the level unchanged is not drift.

## Why it came up

Setting the rubric check for the rerun, then a quiz on high agreement with high drift.

## Misconception

Read the threshold backwards, as if drift of 2 or less fails; 2 or less passes and more than 2 fails.
