---
title: "A computed field is dumped; a property is not"
kind: "concept"
category: "Validating LLM output"
part: "tools"
importance: 2
rubric: {"usage": {"reason": "`importance` is read when `notes` renders a note: 1 of 9.", "grade": 1}, "gap_cost": {"reason": "Dev uses `@computed_field`; the round-trip test fails on its first run, fixed by switching to a property.", "grade": 1}, "centrality": {"reason": "A detail inside the section on model shape.", "grade": 1}, "level": {"reason": "Pydantic gotcha: computed_field is serialized while property is not, breaking round-trips.", "grade": 1}}
session_ids: ["7bd7994f-d30f-4140-af32-3f6b48e1c894"]
sources: [{"kind": "transcript", "ref": "7bd7994f-d30f-4140-af32-3f6b48e1c894:L101"}, {"kind": "transcript", "ref": "7bd7994f-d30f-4140-af32-3f6b48e1c894:L158"}]
tags: ["pydantic"]
---

# A computed field is dumped; a property is not

## Explanation

`@computed_field` adds its value to `model_dump()` output, while a plain `@property` does not. With `extra="forbid"`, a dumped `importance` key is rejected on the way back in, so `model_validate(m.model_dump())` would fail and break the round-trip test. `render_concept` only reads `concept.importance` as an attribute, so a property is enough.

## Why it came up

Choosing how to expose the level computed from the rubric.
