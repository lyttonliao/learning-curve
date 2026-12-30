---
title: "A check that skips without context must be refused at the CLI"
kind: "concept"
category: "Validating LLM output"
part: "fundamentals"
importance: 12
rubric: {"usage": {"reason": "`validate` and `adr` fail closed, `notes` rejects a transcript ref without `--session`: 3 of 17.", "grade": 2}, "gap_cost": {"reason": "Dev lets the CLI skip like the model does; decisions citing lines that are not entries are written as ADRs, found only when someone follows a citation.", "grade": 3}, "centrality": {"reason": "Opens the section on where a check may skip and where it must refuse.", "grade": 2}, "level": {"reason": "Fail open in unit code but fail closed at the trust boundary is a failure-mode judgment from owning a system.", "grade": 2}}
session_ids: ["e695e8d2-658f-462a-aa15-2109d7e5a255", "b4f9d23b-05b8-4534-b29d-d5d91eb63f22"]
sources: [{"kind": "transcript", "ref": "e695e8d2-658f-462a-aa15-2109d7e5a255:L83"}, {"kind": "transcript", "ref": "e695e8d2-658f-462a-aa15-2109d7e5a255:L307"}, {"kind": "transcript", "ref": "b4f9d23b-05b8-4534-b29d-d5d91eb63f22:L483-512"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0040-check-citations-against-the-digest-through-pydantic-validati.md:L26"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0058-validate-and-adr-reject-a-transcript-ref-without-session.md:L13"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0058-validate-and-adr-reject-a-transcript-ref-without-session.md:L18"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0058-validate-and-adr-reject-a-transcript-ref-without-session.md:L26"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0091-make-session-optional-instead-of-adding-a-code-flag.md:L17"}, {"kind": "code", "ref": "6c3f50b:learning_curve/validate.py:L24-29"}, {"kind": "code", "ref": "6c3f50b:learning_curve/notes.py:L33-34"}]
tags: ["validation", "fail-closed"]
---

# A check that skips without context must be refused at the CLI

## Explanation

`Source.check_ref_is_entry_marker` skips when no context is passed: fail open, so unit tests can validate a model with no digest. The CLI is the trust boundary, so `load_decision` fails closed: a transcript ref with no `--session` returns `session_missing` instead of passing unchecked. A `pr` or `commit` ref needs no session, so only the case the check cannot cover is refused.

## Why it came up

Closing the gap where `validate` and `adr` never checked a decision's transcript ref; later, a quiz on why the model validator skips instead of raising: unit tests and `read_front` also validate with no digest, so the rule belongs where the facts are, in the CLI.
