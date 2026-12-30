---
title: "Raise when the success value can look like the error value"
kind: "concept"
category: "Code design"
part: "fundamentals"
importance: 3
rubric: {"usage": {"reason": "`load` serves `validate`, `adr` and `notes`: 3 of 17.", "grade": 2}, "gap_cost": {"reason": "Dev keeps the union return; the notes CLI writes an errors list as concepts or reports valid concepts as errors, found on the first test.", "grade": 1}, "centrality": {"reason": "A detail inside the section on error handling.", "grade": 1}, "level": {"reason": "Raise rather than return an error value that can look like success; mid-level API design.", "grade": 1}}
session_ids: ["ab791f4a-3336-4b30-b1cf-3b5673dfb643", "f7710491-3143-44c8-b144-6ad569bbbbbd"]
sources: [{"kind": "transcript", "ref": "ab791f4a-3336-4b30-b1cf-3b5673dfb643:L492"}, {"kind": "transcript", "ref": "f7710491-3143-44c8-b144-6ad569bbbbbd:L78-98"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0048-load-raises-payloaderror-instead-of-returning-the-value-or-i.md:L13-18"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0048-load-raises-payloaderror-instead-of-returning-the-value-or-i.md:L26"}, {"kind": "code", "ref": "6c3f50b:learning_curve/cli.py:L15-38"}, {"kind": "commit", "ref": "8c06aa2"}]
tags: ["python", "errors", "pydantic"]
---

# Raise when the success value can look like the error value

## Explanation

`load` validates with a `TypeAdapter`, which handles any type, so one function serves `Decision` and `list[Concept]`. It used to return the value or a list of errors, and callers checked `isinstance(result, Decision)`. A `list[Concept]` is a list just like the errors, so `isinstance(result, list)` is true on both, and `isinstance(result, list[Concept])` raises `TypeError`. Raising `PayloadError` carrying the errors keeps the return type one thing.

## Why it came up

Generalising the loader for the notes CLI, then a quiz naming the check that breaks.
