---
title: "Pydantic copies model docstrings into the JSON Schema"
kind: "concept"
category: "Validating LLM output"
part: "tools"
importance: 2
rubric: {"usage": {"reason": "`validate --schema` prints it: 1 of 17.", "grade": 1}, "gap_cost": {"reason": "Dev edits a docstring; the committed schema drifts, caught by the drift test and regenerated.", "grade": 1}, "centrality": {"reason": "A detail inside the section on generating schemas.", "grade": 1}, "level": {"reason": "Pydantic copies docstrings into the JSON schema; tool gotcha.", "grade": 1}}
session_ids: ["4682a595-84cb-4f90-a56b-3b3f76b4ff1c"]
sources: [{"kind": "transcript", "ref": "4682a595-84cb-4f90-a56b-3b3f76b4ff1c:L1131"}, {"kind": "code", "ref": "6c3f50b:learning_curve/models.py:L109-110"}, {"kind": "code", "ref": "6c3f50b:schemas/decision.schema.json:L69"}]
tags: ["pydantic", "schema", "llm"]
---

# Pydantic copies model docstrings into the JSON Schema

## Explanation

`model_json_schema()` puts a model's docstring in the schema's `description`. Shortening the `Decision` docstring therefore changed `schemas/decision.schema.json`, and the drift test failed until the schema was regenerated. The schema is what the LLM fills, so model docstrings are prompt text too.

## Why it came up

Tightening docstrings across the modules.
