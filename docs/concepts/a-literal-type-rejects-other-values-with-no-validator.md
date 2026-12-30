---
title: "A `Literal` type rejects other values with no validator"
kind: "concept"
category: "Validating LLM output"
part: "tools"
importance: 3
rubric: {"usage": {"reason": "`Literal` fields (`kind`, `status`, `part`) validate in `validate`, `adr`, `notes`, `code refs`, `code drift` and `course list` (through `read_front`): 6 of 17.", "grade": 2}, "gap_cost": {"reason": "Dev writes a field validator to restrict the values; extra code and tests, found in review and deleted.", "grade": 1}, "centrality": {"reason": "A detail inside the section on field constraints.", "grade": 1}, "level": {"reason": "Using Literal types for enum validation in Pydantic is mid-level typing practice.", "grade": 1}}
session_ids: ["4682a595-84cb-4f90-a56b-3b3f76b4ff1c", "6a9fdc9c-0206-4024-852f-2d06e022e086"]
sources: [{"kind": "transcript", "ref": "4682a595-84cb-4f90-a56b-3b3f76b4ff1c:L513-523"}, {"kind": "transcript", "ref": "6a9fdc9c-0206-4024-852f-2d06e022e086:L261"}, {"kind": "transcript", "ref": "6a9fdc9c-0206-4024-852f-2d06e022e086:L290-325"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0002-source-is-a-nested-model-not-one-encoded-string.md:L17"}, {"kind": "code", "ref": "6c3f50b:learning_curve/models.py:L50"}, {"kind": "code", "ref": "6c3f50b:learning_curve/models.py:L174"}]
tags: ["pydantic"]
---

# A `Literal` type rejects other values with no validator

## Explanation

`kind: Literal["concept", "tradeoff", "debug"]` is the check itself: Pydantic rejects any other value at the type level with a `literal_error` at `loc == ("kind",)`, and no `@field_validator` is written. Like `Field(max_length=600)`, it checks one field alone; comparing fields needs a `@model_validator`.

## Why it came up

Quiz predicting the error for an out-of-range value; later, a quiz on `"part": "Fundamentals"` raising `literal_error`.

## Misconception

Thought a field validator rejects the value; the `Literal` annotation does it, with no validator code.
