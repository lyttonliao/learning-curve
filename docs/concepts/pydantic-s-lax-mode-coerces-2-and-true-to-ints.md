---
title: "Pydantic's lax mode coerces \"2\" and true to ints"
kind: "debug"
category: "Validating LLM output"
part: "tools"
importance: 8
rubric: {"usage": {"reason": "Grades validate in `notes`, and in `course list` and `code drift` through `read_front`, plus `pytest`: 4 of 17.", "grade": 2}, "gap_cost": {"reason": "An extractor writes `\"grade\": true` by habit; every note silently gets grade 1, and the batch is re-extracted once noticed.", "grade": 2}, "centrality": {"reason": "Opens the section on strict types at the boundary.", "grade": 2}, "level": {"reason": "Pydantic lax-mode coercion hides type mistakes; tool gotcha.", "grade": 1}}
session_ids: ["6a9fdc9c-0206-4024-852f-2d06e022e086"]
sources: [{"kind": "transcript", "ref": "6a9fdc9c-0206-4024-852f-2d06e022e086:L532-581"}, {"kind": "code", "ref": "6c3f50b:learning_curve/models.py:L149"}, {"kind": "code", "ref": "6c3f50b:tests/test_models.py:L251-254"}, {"kind": "commit", "ref": "54b95d0"}]
tags: ["pydantic", "coercion"]
---

# Pydantic's lax mode coerces "2" and true to ints

## Explanation

By default Pydantic validates in lax mode: an `int` field accepts `"2"` as 2 and `true` as 1, with no error. A test expecting `grade: true` to fail reported DID NOT RAISE. For LLM output that hides schema mistakes: an extractor keeping the old `yes: true` habit would give every note grade 1. `Field(strict=True)` makes both an `int_type` error at `("rubric", "gap_cost", "grade")`, which goes back to the model for retry.

## Why it came up

Writing the graded rubric model, then a quiz on what `"2"` and `true` became.

## Misconception

Thought `"2"` and `true` would fail validation, or pass and raise `TypeError` when summed; lax mode silently converted both to valid ints.
