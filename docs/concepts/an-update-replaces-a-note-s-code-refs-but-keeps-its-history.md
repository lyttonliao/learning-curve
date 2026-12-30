---
title: "An update replaces a note's code refs but keeps its history"
kind: "concept"
category: "Pipeline design"
part: "project"
importance: 8
rubric: {"usage": {"reason": "`notes` writes the merge, `code drift` reads its result, plus pytest: 3 of 17.", "grade": 2}, "gap_cost": {"reason": "Keeping old code refs, every re-cited note shows in `code drift` on every run and buries real drift; fixed by changing the merge and re-saving the affected notes.", "grade": 2}, "centrality": {"reason": "Opens the section on how an update merges into an existing note.", "grade": 2}, "level": {"reason": "Separating present-state evidence from historical evidence when merging records is learned owning a system.", "grade": 2}}
session_ids: []
sources: [{"kind": "code", "ref": "6c3f50b:learning_curve/concept.py:L109-120"}, {"kind": "code", "ref": "6c3f50b:tests/test_concept.py:L77-87"}, {"kind": "commit", "ref": "372f8f2"}, {"kind": "commit", "ref": "2f414eb"}]
tags: ["updates", "drift"]
---

# An update replaces a note's code refs but keeps its history

## Explanation

When an update brings code refs, `plan_concept` drops the note's old ones and keeps its transcript and commit sources, old first. A code ref shows code at one commit, so an old one keeps differing from HEAD and `code drift` would flag a re-cited note forever. Transcripts and commits record history, which does not go stale. `misconception` follows the same rule: an update that omits it keeps the old section, since a past mistake stays evidence of a gap; a new one replaces it.

## Why it came up

Two commits state the reasons: merged old code refs made drift list re-cited notes forever, and an update had to repeat a note's misconception or be rejected, so code-lesson updates could not touch session notes that had one.
