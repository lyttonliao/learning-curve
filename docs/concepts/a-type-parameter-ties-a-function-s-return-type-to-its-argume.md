---
title: "A type parameter ties a function's return type to its argument"
kind: "concept"
category: "Python typing"
part: "fundamentals"
importance: 3
rubric: {"usage": {"reason": "`load` serves `validate`, `adr` and `notes`: 3 of 17.", "grade": 2}, "gap_cost": {"reason": "Dev returns a plain union or `Any`; mypy stops checking callers' field access, and a typo surfaces at runtime, fixed locally.", "grade": 1}, "centrality": {"reason": "A detail inside the section on typing helpers.", "grade": 1}, "level": {"reason": "Generic type parameters tying return to argument type are mid-level typing.", "grade": 1}}
session_ids: ["4682a595-84cb-4f90-a56b-3b3f76b4ff1c", "f7710491-3143-44c8-b144-6ad569bbbbbd"]
sources: [{"kind": "transcript", "ref": "4682a595-84cb-4f90-a56b-3b3f76b4ff1c:L714"}, {"kind": "transcript", "ref": "f7710491-3143-44c8-b144-6ad569bbbbbd:L78"}, {"kind": "code", "ref": "6c3f50b:learning_curve/cli.py:L23"}]
tags: ["python", "typing", "mypy"]
---

# A type parameter ties a function's return type to its argument

## Explanation

Python 3.12 syntax (PEP 695, Python Enhancement Proposal 695) declares a type variable in brackets: `def load[T](adapter: TypeAdapter[T], ...) -> T`. Passing `TypeAdapter(list[Concept])` makes mypy type the result as `list[Concept]`; a bound such as `[M: Strict]` limits what `T` may be. One loader then serves every model without casts.

## Why it came up

Generalising the payload loader so the concept CLI could reuse it.
