---
title: "`Annotated` attaches constraints without changing the type"
kind: "concept"
category: "Python typing"
part: "tools"
importance: 4
rubric: {"usage": {"reason": "`NonEmpty` types fields of every model, used by `validate`, `adr` and `notes`: 3 of 9.", "grade": 2}, "gap_cost": {"reason": "Dev repeats `Field(min_length=1)` per field and misses one; a blank string passes, caught by a test, fixed in one line.", "grade": 1}, "centrality": {"reason": "Section idea: metadata on types read by tools, reusable constraints", "grade": 2}, "level": {"reason": "Annotated attaching metadata constraints to a type is mid-level typing.", "grade": 1}}
session_ids: ["986bed3c-0c09-43de-bb13-a65782b0cb7e"]
sources: [{"kind": "transcript", "ref": "986bed3c-0c09-43de-bb13-a65782b0cb7e:L243-247"}]
tags: ["typing", "pydantic"]
---

# `Annotated` attaches constraints without changing the type

## Explanation

`NonEmpty = Annotated[str, Field(min_length=1)]` is an ordinary type alias. `Annotated[T, metadata]` means a `T` plus extra info tools can read: mypy ignores the metadata and sees `str`, Pydantic reads it and enforces `min_length=1`. The alias reuses the constraint on every field. It replaces Pydantic v1's `constr(min_length=1)`, which mypy handled poorly.

## Why it came up

The dev asked whether `Literal` and the `NonEmpty` annotation were new syntax.
