---
title: "`after` validators get typed fields; `before` gets raw input"
kind: "concept"
category: "Validating LLM output"
part: "tools"
importance: 3
rubric: {"usage": {"reason": "Every model validator runs in `validate`, `adr`, `notes`, `code refs`, `code drift` and `course list` (through `read_front`): 6 of 17.", "grade": 2}, "gap_cost": {"reason": "Dev expects all errors in one pass and is confused when a cross-field error appears after fixing others; costs one extra retry.", "grade": 1}, "centrality": {"reason": "A Pydantic detail inside validator ordering.", "grade": 1}, "level": {"reason": "Pydantic gotcha: after validators run only once all fields pass, hiding later errors.", "grade": 1}}
session_ids: ["986bed3c-0c09-43de-bb13-a65782b0cb7e", "c683d3df-d28b-44ba-8e33-93fbc8982722", "e695e8d2-658f-462a-aa15-2109d7e5a255"]
sources: [{"kind": "transcript", "ref": "986bed3c-0c09-43de-bb13-a65782b0cb7e:L170-179"}, {"kind": "transcript", "ref": "c683d3df-d28b-44ba-8e33-93fbc8982722:L95"}, {"kind": "transcript", "ref": "c683d3df-d28b-44ba-8e33-93fbc8982722:L100-106"}, {"kind": "transcript", "ref": "e695e8d2-658f-462a-aa15-2109d7e5a255:L121-152"}, {"kind": "code", "ref": "6c3f50b:learning_curve/models.py:L55-64"}, {"kind": "code", "ref": "6c3f50b:learning_curve/models.py:L122-127"}]
tags: ["pydantic", "validation"]
---

# `after` validators get typed fields; `before` gets raw input

## Explanation

`mode="after"` validators run on the constructed model, so they run only once every field validated. A payload with one option, a reversed ref and an extra key returned those three errors, but not `chosen: "Memcached"`: `check_valid_chosen` never ran. Fix the field errors and the cross-field error appears, so errors come in two rounds. `before` and `wrap` see raw input and could report all at once but must tolerate malformed fields.

## Why it came up

Demo of a bad payload and a quiz on the missing `chosen` error. Later, a test passing `CONCEPT_GOOD` to `Decision` got 17 field errors and no marker message.
