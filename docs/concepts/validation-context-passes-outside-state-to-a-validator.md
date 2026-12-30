---
title: "Validation context passes outside state to a validator"
kind: "concept"
category: "Validating LLM output"
part: "tools"
importance: 12
rubric: {"usage": {"reason": "The citation checks read context in `validate`, `adr`, `notes`, `code refs` and `code drift`: 5 of 17.", "grade": 2}, "gap_cost": {"reason": "A caller forgets `context=`; the check skips silently and notes citing lines that are not entries are written, found only when someone follows a citation.", "grade": 3}, "centrality": {"reason": "Opens the section on validating against data outside the payload.", "grade": 2}, "level": {"reason": "Pydantic validation context passes outside state to validators; tool API.", "grade": 1}}
session_ids: ["9d1f23e0-66b4-4381-b83c-1a23d1541030", "7bd7994f-d30f-4140-af32-3f6b48e1c894", "f7710491-3143-44c8-b144-6ad569bbbbbd", "e695e8d2-658f-462a-aa15-2109d7e5a255"]
sources: [{"kind": "transcript", "ref": "9d1f23e0-66b4-4381-b83c-1a23d1541030:L82"}, {"kind": "transcript", "ref": "9d1f23e0-66b4-4381-b83c-1a23d1541030:L302-310"}, {"kind": "transcript", "ref": "7bd7994f-d30f-4140-af32-3f6b48e1c894:L49-65"}, {"kind": "transcript", "ref": "7bd7994f-d30f-4140-af32-3f6b48e1c894:L109"}, {"kind": "transcript", "ref": "f7710491-3143-44c8-b144-6ad569bbbbbd:L78-98"}, {"kind": "transcript", "ref": "f7710491-3143-44c8-b144-6ad569bbbbbd:L240-267"}, {"kind": "transcript", "ref": "e695e8d2-658f-462a-aa15-2109d7e5a255:L83"}, {"kind": "transcript", "ref": "e695e8d2-658f-462a-aa15-2109d7e5a255:L152"}, {"kind": "code", "ref": "6c3f50b:learning_curve/code.py:L162-174"}, {"kind": "code", "ref": "6c3f50b:learning_curve/code.py:L186-192"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0040-check-citations-against-the-digest-through-pydantic-validati.md:L17"}, {"kind": "code", "ref": "6c3f50b:learning_curve/models.py:L66-81"}, {"kind": "code", "ref": "6c3f50b:learning_curve/cli.py:L41-53"}]
tags: ["pydantic"]
---

# Validation context passes outside state to a validator

## Explanation

`Concept.model_validate(payload, context=ctx)` hands `ctx` to this one run; a validator that declares `info: ValidationInfo` reads `info.context`. The ref's lines arrive in the payload; the set of valid lines only the digest knows, so it comes through context. It reaches nested models, so one check on `Source` covers `Concept.sources[i]` and `Decision.source`. Without `context=`, the check returns early: tests call `model_validate` with no digest in hand. The check is context-gated, not moved: the notes CLI must pass the markers, or refs go unchecked.

## Why it came up

Choosing how to check citations against the digest, then the dev asking how the state is passed, then a quiz on why the check skips. Later, moving the check to `Source` so decisions get it.

## Misconception

Thought the outside state was the ref's start and end markers (they are in the payload), and that the notes CLI runs its own copy of the check (it only passes the markers in).
