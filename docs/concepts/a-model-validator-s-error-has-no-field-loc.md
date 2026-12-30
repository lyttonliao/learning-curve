---
title: "A model validator's error has no field `loc`"
kind: "concept"
category: "Validating LLM output"
part: "tools"
importance: 3
rubric: {"usage": {"reason": "Model validators run in `validate`, `adr`, `notes`, `code refs`, `code drift` and `course list` (through `read_front`): 6 of 17.", "grade": 2}, "gap_cost": {"reason": "Dev asserts a field `loc` for a cross-field error and the test fails on its first run; fixed by matching the message.", "grade": 1}, "centrality": {"reason": "A Pydantic detail inside error reporting.", "grade": 1}, "level": {"reason": "Pydantic gotcha: model-level validator errors carry an empty loc.", "grade": 1}}
session_ids: ["f75bdf11-09f0-4a05-a974-ea9414f29c3e"]
sources: [{"kind": "transcript", "ref": "f75bdf11-09f0-4a05-a974-ea9414f29c3e:L280-290"}, {"kind": "transcript", "ref": "f75bdf11-09f0-4a05-a974-ea9414f29c3e:L234"}, {"kind": "code", "ref": "6c3f50b:tests/test_models.py:L100-105"}]
tags: ["pydantic", "testing"]
---

# A model validator's error has no field `loc`

## Explanation

Field constraints attach errors to their field: `{"chosen": " "}` gives `loc == ("chosen",)`. A `model_validator(mode="after")` checks a relationship between fields, so no single field owns the error and `loc` is `()`; `chosen="poetry"` is a valid string that matches no option. A nested model's validator gets its holder's path, `("source",)`. Tests match model-level errors on the message instead.

## Why it came up

Quiz on why the `chosen` test case expects an empty `loc`.

## Misconception

Thought `loc` was empty because the option or value did not exist; `poetry` exists as a string, and the error is model-level because it compares fields.
