---
title: "Agreement measures accuracy; drift measures reliability"
kind: "concept"
category: "Grading with an LLM"
part: "fundamentals"
importance: 4
rubric: {"usage": {"reason": "Context only: the check runs by hand outside the 17 entry points.", "grade": 0}, "gap_cost": {"reason": "Dev measures one run's agreement only; an unreliable rubric passes, quiz selection becomes noise, and every grade is re-extracted once noticed.", "grade": 2}, "centrality": {"reason": "Opens the section on measuring a grader.", "grade": 2}, "level": {"reason": "Distinguishing accuracy (agreement) from reliability (drift) in grading is evaluation methodology.", "grade": 2}}
session_ids: ["4c397b59-1599-4c59-a9a0-25bdc88630ac", "0533bd23-2473-4388-a5bd-83fa056cc10c", "962fc379-f047-46cc-9274-c97f33685019"]
sources: [{"kind": "transcript", "ref": "4c397b59-1599-4c59-a9a0-25bdc88630ac:L271-298"}, {"kind": "transcript", "ref": "4c397b59-1599-4c59-a9a0-25bdc88630ac:L330-338"}, {"kind": "transcript", "ref": "0533bd23-2473-4388-a5bd-83fa056cc10c:L184"}, {"kind": "transcript", "ref": "0533bd23-2473-4388-a5bd-83fa056cc10c:L317"}, {"kind": "transcript", "ref": "962fc379-f047-46cc-9274-c97f33685019:L1253-1261"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0063-check-the-rubric-against-the-golden-set-during-the-live-reru.md:L18"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0066-run-the-drift-check-as-two-blind-subagent-extractions.md:L17"}]
tags: ["evals", "reliability"]
---

# Agreement measures accuracy; drift measures reliability

## Explanation

Agreement with a golden set asks whether the rubric hits the right level; drift between two runs on the same session asks whether it gives the same answer twice. They fail separately: 13 of 15 agreement with 5 drifting notes fails the check, because a third of the levels flip between runs, so 13 of 15 is one lucky sample. Drift counts levels, not answers: a flipped answer that leaves the level unchanged is not drift.

## Why it came up

Setting the rubric check for the rerun, then a quiz on high agreement with high drift; later, a quiz on what blind graders agreeing on centrality shows and what it cannot.

## Misconception

Read the threshold backwards, as if drift of 2 or less fails; 2 or less passes and more than 2 fails.
