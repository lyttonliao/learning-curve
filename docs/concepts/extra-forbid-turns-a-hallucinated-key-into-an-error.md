---
title: "`extra=\"forbid\"` turns a hallucinated key into an error"
kind: "concept"
category: "Validating LLM output"
part: "tools"
importance: 8
rubric: {"usage": {"reason": "`Strict` is the base of every model, validated in `validate`, `adr`, `notes`, `code refs`, `code drift` and `course list` (through `read_front`): 6 of 17.", "grade": 2}, "gap_cost": {"reason": "Without forbid, Claude misspells `upgrade_trigger`, the value is dropped and a provisional ADR is written without it; found on reading the ADR, fixed by rewriting it.", "grade": 2}, "centrality": {"reason": "Strictness against hallucinated keys; a section-level idea for LLM payloads", "grade": 2}, "level": {"reason": "extra=forbid to reject unknown keys is mid-level Pydantic usage.", "grade": 1}}
session_ids: ["986bed3c-0c09-43de-bb13-a65782b0cb7e", "7bd7994f-d30f-4140-af32-3f6b48e1c894"]
sources: [{"kind": "transcript", "ref": "986bed3c-0c09-43de-bb13-a65782b0cb7e:L239"}, {"kind": "transcript", "ref": "7bd7994f-d30f-4140-af32-3f6b48e1c894:L129"}, {"kind": "transcript", "ref": "7bd7994f-d30f-4140-af32-3f6b48e1c894:L158"}, {"kind": "code", "ref": "6c3f50b:learning_curve/models.py:L10-13"}, {"kind": "code", "ref": "6c3f50b:tests/test_models.py:L46"}]
tags: ["pydantic", "llm"]
---

# `extra="forbid"` turns a hallucinated key into an error

## Explanation

`ConfigDict(extra="forbid")` rejects unknown keys instead of dropping them, and adds `additionalProperties: false` to the JSON Schema, so Claude sees that unknown keys fail. Without it, a misspelled key such as `upgrade_triger` would be silently ignored. It also guards derived values: once `importance` is computed from the rubric, a payload that sets `importance` directly is rejected, so the model cannot grade importance itself.

## Why it came up

Designing the strict base model, and later replacing the stored importance with a rubric.
