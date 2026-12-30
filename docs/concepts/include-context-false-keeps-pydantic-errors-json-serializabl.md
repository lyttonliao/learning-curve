---
title: "`include_context=False` keeps Pydantic errors JSON-serializable"
kind: "debug"
category: "Validating LLM output"
part: "tools"
importance: 2
rubric: {"usage": {"reason": "`validate`, `adr` and `notes` print validation errors: 3 of 17.", "grade": 2}, "gap_cost": {"reason": "Dev passes `errors()` straight to `json.dumps`; the first invalid payload that fails a model validator crashes with TypeError, fixed with the flag.", "grade": 1}, "centrality": {"reason": "A Pydantic flag AI looks up when the error appears.", "grade": 0}, "level": {"reason": "Pydantic gotcha: error ctx holds a live exception that breaks json.dumps.", "grade": 1}}
session_ids: ["601fbf50-9f56-497a-9cce-540b484246a6"]
sources: [{"kind": "transcript", "ref": "601fbf50-9f56-497a-9cce-540b484246a6:L127"}, {"kind": "transcript", "ref": "601fbf50-9f56-497a-9cce-540b484246a6:L135"}, {"kind": "code", "ref": "6c3f50b:learning_curve/cli.py:L36-38"}]
tags: ["pydantic", "json"]
---

# `include_context=False` keeps Pydantic errors JSON-serializable

## Explanation

For a `ValueError` raised in a model validator, each error's `ctx` holds the live exception object, which `json.dumps` cannot serialize, so the error path would crash with `TypeError`. `e.errors(include_url=False, include_context=False)` drops `ctx` and the docs link. Each error still carries `input`, which echoes the payload back.

## Why it came up

Printing validation errors as JSON from the `validate` CLI.
