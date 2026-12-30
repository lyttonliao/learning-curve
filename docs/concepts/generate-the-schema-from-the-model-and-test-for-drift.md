---
title: "Generate the schema from the model and test for drift"
kind: "concept"
category: "Validating LLM output"
part: "project"
importance: 4
rubric: {"usage": {"reason": "`validate --schema` and the drift test in `pytest`: 2 of 17.", "grade": 2}, "gap_cost": {"reason": "Dev edits `models.py` without regenerating; Claude writes payloads to the stale schema and `validate` rejects them, found at once and fixed by regenerating.", "grade": 1}, "centrality": {"reason": "Opens the section on one source of truth for a schema.", "grade": 2}, "level": {"reason": "Generated schema plus drift test is mid-level", "grade": 1}}
session_ids: ["601fbf50-9f56-497a-9cce-540b484246a6", "f75bdf11-09f0-4a05-a974-ea9414f29c3e"]
sources: [{"kind": "transcript", "ref": "601fbf50-9f56-497a-9cce-540b484246a6:L432-437"}, {"kind": "transcript", "ref": "f75bdf11-09f0-4a05-a974-ea9414f29c3e:L116"}, {"kind": "transcript", "ref": "f75bdf11-09f0-4a05-a974-ea9414f29c3e:L122-135"}, {"kind": "code", "ref": "6c3f50b:tests/test_validate.py:L55"}, {"kind": "code", "ref": "6c3f50b:tests/test_validate.py:L86-88"}, {"kind": "code", "ref": "6c3f50b:tests/test_skills.py:L41-46"}, {"kind": "code", "ref": "6c3f50b:tests/test_skills.py:L19-38"}, {"kind": "commit", "ref": "5d637dd"}]
tags: ["schema", "testing"]
---

# Generate the schema from the model and test for drift

## Explanation

A drift test checks two copies of one fact still match: the committed `schemas/decision.schema.json` and `Decision.model_json_schema()`. Add a field and forget to regenerate, and it fails. It compares `json.loads` of both sides, so indentation, line breaks and key order do not matter.

## Why it came up

The dev asked what a drift test is.
