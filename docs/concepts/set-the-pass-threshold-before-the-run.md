---
title: "Set the pass threshold before the run"
kind: "concept"
category: "Grading with an LLM"
part: "fundamentals"
importance: 2
rubric: {"usage": {"reason": "Context only: the check runs by hand outside the 17 entry points.", "grade": 0}, "gap_cost": {"reason": "Dev picks the bar after seeing the score; a weak rubric is kept and quiz selection ranks the wrong notes until re-checked.", "grade": 2}, "centrality": {"reason": "A detail inside the section on measuring a grader.", "grade": 1}, "level": {"reason": "Set the pass threshold before the run (pre-registration); evaluation methodology.", "grade": 2}}
session_ids: ["4c397b59-1599-4c59-a9a0-25bdc88630ac"]
sources: [{"kind": "transcript", "ref": "4c397b59-1599-4c59-a9a0-25bdc88630ac:L251"}, {"kind": "transcript", "ref": "4c397b59-1599-4c59-a9a0-25bdc88630ac:L271"}, {"kind": "code", "ref": "6c3f50b:DESIGN.md:L191"}, {"kind": "code", "ref": "6c3f50b:DESIGN.md:L232"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0063-check-the-rubric-against-the-golden-set-during-the-live-reru.md:L18"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0063-check-the-rubric-against-the-golden-set-during-the-live-reru.md:L26"}]
tags: ["evals"]
---

# Set the pass threshold before the run

## Explanation

The rubric check wrote "agreement at least 75% of matched notes, drift at most 2" into DESIGN.md before any extraction. Decided afterwards, a 68% result gets argued into "close enough". State it as a share, not a count: "12 of 16" may be unreachable when fewer than 16 notes match.

## Why it came up

Defining when the rubric is kept or replaced by a separate grading call.
