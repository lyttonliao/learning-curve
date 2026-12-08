---
title: "A check that skips without context must fail closed at the CLI"
kind: "concept"
category: "Validating LLM output"
part: "fundamentals"
importance: 12
rubric: {"usage": {"reason": "`validate` and `adr` fail closed, `notes` requires `--session`: 3 of 9.", "grade": 2}, "gap_cost": {"reason": "Dev lets the CLI skip like the model does; decisions citing lines that are not entries are written as ADRs, found only when someone follows a citation.", "grade": 3}, "centrality": {"reason": "Opens the section on where a check may skip and where it must refuse.", "grade": 2}}
session_ids: ["e695e8d2-658f-462a-aa15-2109d7e5a255"]
sources: [{"kind": "transcript", "ref": "e695e8d2-658f-462a-aa15-2109d7e5a255:L83"}, {"kind": "transcript", "ref": "e695e8d2-658f-462a-aa15-2109d7e5a255:L307"}]
tags: ["validation", "fail-closed"]
---

# A check that skips without context must fail closed at the CLI

## Explanation

`Source.check_ref_is_entry_marker` skips when no context is passed: fail open, so unit tests can validate a model with no digest. The CLI is the trust boundary, so `load_decision` fails closed: a transcript ref with no `--session` returns `session_missing` instead of passing unchecked. A `pr` or `commit` ref needs no session, so only the case the check cannot cover is refused.

## Why it came up

Closing the gap where `validate` and `adr` never checked a decision's transcript ref.
