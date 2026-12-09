---
title: "Name each LLM answer; a list carries meaning only by position"
kind: "concept"
category: "Validating LLM output"
part: "fundamentals"
importance: 6
rubric: {"usage": {"reason": "`Rubric` validates in `notes`: 1 of 9.", "grade": 1}, "gap_cost": {"reason": "Dev uses a list; the model answers in another order, grades land on the wrong dimensions silently, and every note must be re-extracted once noticed.", "grade": 2}, "centrality": {"reason": "Opens the section on shaping a schema for an LLM.", "grade": 2}, "level": {"reason": "Named fields rather than positional lists so LLM structured output errors are caught; LLM-system design.", "grade": 2}}
session_ids: ["7bd7994f-d30f-4140-af32-3f6b48e1c894"]
sources: [{"kind": "transcript", "ref": "7bd7994f-d30f-4140-af32-3f6b48e1c894:L158-177"}]
tags: ["pydantic", "llm", "schema"]
---

# Name each LLM answer; a list carries meaning only by position

## Explanation

`Rubric` has named fields instead of `list[Answer]`. The LLM fills a JSON schema: a list shows identical slots, so answers in the wrong order still validate and are scored as the wrong question, with no error. Named fields make the schema label each question, `"usage": {...}`, and error locations read `("rubric", "usage", "reason")` instead of `("rubric", 0, "reason")`.

## Why it came up

Quiz on the shape of the rubric model.
