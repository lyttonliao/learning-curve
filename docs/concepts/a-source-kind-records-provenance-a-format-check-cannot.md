---
title: "A source kind records provenance a format check cannot"
kind: "concept"
category: "Validating LLM output"
part: "project"
importance: 6
rubric: {"usage": {"reason": "`Source` validates in `validate`, `adr`, `notes`, `code refs`, `code drift` and `course list` (through `read_front`): 6 of 17.", "grade": 2}, "gap_cost": {"reason": "Dev cites user-stated decisions as `inferred`; the course shows them as unconfirmed guesses, fixed by relabelling ADRs.", "grade": 2}, "centrality": {"reason": "A detail inside the section on the source schema.", "grade": 1}, "level": {"reason": "Recording provenance as a separate field because format cannot carry it is a data-trust design concern.", "grade": 2}}
session_ids: ["9b32ddf7-040f-498f-b40c-713ee06a51dd"]
sources: [{"kind": "transcript", "ref": "9b32ddf7-040f-498f-b40c-713ee06a51dd:L320"}, {"kind": "transcript", "ref": "9b32ddf7-040f-498f-b40c-713ee06a51dd:L416-422"}, {"kind": "code", "ref": "6c3f50b:DESIGN.md:L88"}, {"kind": "code", "ref": "6c3f50b:DESIGN.md:L94"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0057-add-a-commit-source-kind-instead-of-citing-commits-as-inferr.md:L13"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0057-add-a-commit-source-kind-instead-of-citing-commits-as-inferr.md:L19"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0057-add-a-commit-source-kind-instead-of-citing-commits-as-inferr.md:L27"}, {"kind": "code", "ref": "6c3f50b:learning_curve/models.py:L29-30"}, {"kind": "code", "ref": "6c3f50b:learning_curve/models.py:L50"}, {"kind": "commit", "ref": "be01102"}]
tags: ["provenance", "schema"]
---

# A source kind records provenance a format check cannot

## Explanation

`commit` and `inferred` share one SHA pattern, so the regex cannot tell them apart. The kind says who stands behind the decision: `commit` means the user stated it and it landed in that SHA; `inferred` means the extractor guessed it from history. Later code can badge inferred ADRs, ask the user to confirm them, or weight them lower, without rereading anything.

## Why it came up

Adding a `commit` source kind for the decision skill, then the dev asking what differs from `inferred`.
