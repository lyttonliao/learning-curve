---
title: "`model_dump(mode=\"json\")` converts to JSON types"
kind: "concept"
category: "Validating LLM output"
part: "tools"
importance: 3
rubric: {"usage": {"reason": "`validate` prints the dumped model and `notes` dumps the rubric to frontmatter: 2 of 17.", "grade": 2}, "gap_cost": {"reason": "Dev compares `model_dump()` to a JSON fixture and the test fails on the date at once; fixed by `mode=\"json\"`.", "grade": 1}, "centrality": {"reason": "A Pydantic serialization detail.", "grade": 1}, "level": {"reason": "model_dump mode=json converts to JSON types; Pydantic API detail.", "grade": 1}}
session_ids: ["f75bdf11-09f0-4a05-a974-ea9414f29c3e"]
sources: [{"kind": "transcript", "ref": "f75bdf11-09f0-4a05-a974-ea9414f29c3e:L303-313"}, {"kind": "code", "ref": "6c3f50b:tests/test_models.py:L24-26"}, {"kind": "code", "ref": "6c3f50b:learning_curve/concept.py:L21"}]
tags: ["pydantic", "json"]
---

# `model_dump(mode="json")` converts to JSON types

## Explanation

Both calls return a dict, not text. `model_dump()` keeps Python objects, so `date` stays `datetime.date(2026, 11, 18)` and does not equal `"2026-11-18"` in a JSON fixture. `mode="json"` converts values to JSON-compatible types, so `date` becomes the ISO string. A round-trip test `model_validate(GOOD).model_dump(mode="json") == GOOD` catches a validator that silently changes a value.

## Why it came up

Quiz on the round-trip test in chunk B.

## Misconception

Thought `mode="json"` adds line breaks and separators; both return dicts, and only the value types differ.
