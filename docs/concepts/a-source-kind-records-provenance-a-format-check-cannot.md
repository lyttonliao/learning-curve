---
title: "A source kind records provenance a format check cannot"
kind: "concept"
category: "Validating LLM output"
part: "project"
importance: 6
rubric: {"usage": {"reason": "`Source` validates in `validate`, `adr` and `notes`: 3 of 9.", "grade": 2}, "gap_cost": {"reason": "Dev cites user-stated decisions as `inferred`; the course shows them as unconfirmed guesses, fixed by relabelling ADRs.", "grade": 2}, "centrality": {"reason": "A detail inside the section on the source schema.", "grade": 1}, "level": {"reason": "Recording provenance as a separate field because format cannot carry it is a data-trust design concern.", "grade": 2}}
session_ids: ["9b32ddf7-040f-498f-b40c-713ee06a51dd"]
sources: [{"kind": "transcript", "ref": "9b32ddf7-040f-498f-b40c-713ee06a51dd:L320"}, {"kind": "transcript", "ref": "9b32ddf7-040f-498f-b40c-713ee06a51dd:L416-422"}]
tags: ["provenance", "schema"]
---

# A source kind records provenance a format check cannot

## Explanation

`commit` and `inferred` share one SHA pattern, so the regex cannot tell them apart. The kind says who stands behind the decision: `commit` means the user stated it and it landed in that SHA; `inferred` means the extractor guessed it from history. Later code can badge inferred ADRs, ask the user to confirm them, or weight them lower, without rereading anything.

## Why it came up

Adding a `commit` source kind for the decision skill, then the dev asking what differs from `inferred`.
