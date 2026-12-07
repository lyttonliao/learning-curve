---
title: "`extra=\"forbid\"` turns a hallucinated key into an error"
kind: "concept"
category: "Validating LLM output"
part: "tools"
importance: 8
rubric: {"usage": {"reason": "`Strict` is the base of every model used by `validate`, `adr` and `notes`: 3 of 9.", "grade": 2}, "gap_cost": {"reason": "Without forbid, Claude misspells `upgrade_trigger`, the value is dropped and a provisional ADR is written without it; found on reading the ADR, fixed by rewriting it.", "grade": 2}, "centrality": {"reason": "Strictness against hallucinated keys; a section-level idea for LLM payloads", "grade": 2}}
session_ids: ["986bed3c-0c09-43de-bb13-a65782b0cb7e"]
sources: [{"kind": "transcript", "ref": "986bed3c-0c09-43de-bb13-a65782b0cb7e:L239"}]
tags: ["pydantic", "validation"]
---

# `extra="forbid"` turns a hallucinated key into an error

## Explanation

`ConfigDict(extra="forbid")` rejects unknown keys instead of dropping them, and adds `additionalProperties: false` to the JSON Schema, so Claude sees that unknown keys fail. Without it, a misspelled key such as `upgrade_triger` would be silently ignored.

## Why it came up

Gotchas in the toy model's output.
