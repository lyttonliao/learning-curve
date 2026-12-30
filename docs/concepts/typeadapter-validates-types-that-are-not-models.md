---
title: "TypeAdapter validates types that are not models"
kind: "concept"
category: "Validating LLM output"
part: "tools"
importance: 3
rubric: {"usage": {"reason": "`load` takes an adapter in `validate`, `adr` and `notes`: 3 of 17.", "grade": 2}, "gap_cost": {"reason": "Dev loops `Concept.model_validate` per item; errors lose their list index and the loader forks per type, a local fix.", "grade": 1}, "centrality": {"reason": "A detail inside the section on Pydantic validation.", "grade": 1}, "level": {"reason": "TypeAdapter validates non-model types; Pydantic API.", "grade": 1}}
session_ids: ["f7710491-3143-44c8-b144-6ad569bbbbbd"]
sources: [{"kind": "transcript", "ref": "f7710491-3143-44c8-b144-6ad569bbbbbd:L78-81"}, {"kind": "code", "ref": "6c3f50b:learning_curve/notes.py:L36"}, {"kind": "code", "ref": "6c3f50b:learning_curve/validate.py:L25"}, {"kind": "code", "ref": "6c3f50b:learning_curve/cli.py:L23-31"}]
tags: ["pydantic"]
---

# TypeAdapter validates types that are not models

## Explanation

`Model.model_validate` only exists on a `BaseModel`. `TypeAdapter(list[Concept])` wraps any type (a list, a union, a `TypedDict`) and gives it `validate_python`, `validate_json` and `json_schema`, with error locations that include the list index, such as `[1, "session_ids"]`. One `load(adapter, ...)` then validates a `Decision` and a `list[Concept]` the same way.

## Why it came up

The notes CLI needed to validate a JSON list of concepts with the loader `validate` and `adr` use.
