---
title: "Cross-field rules need a model validator"
kind: "concept"
category: "Validating LLM output"
part: "tools"
importance: 8
rubric: {"usage": {"reason": "`Decision` and `Source` validators run in `validate`, `adr` and `notes`: 3 of 9.", "grade": 2}, "gap_cost": {"reason": "Dev writes rule 6 one-directional, so a provisional decision without a trigger is accepted; caught by a parametrize case and fixed in the validator.", "grade": 2}, "centrality": {"reason": "Opens the section on rules that span fields.", "grade": 2}}
session_ids: ["986bed3c-0c09-43de-bb13-a65782b0cb7e"]
sources: [{"kind": "transcript", "ref": "986bed3c-0c09-43de-bb13-a65782b0cb7e:L149-159"}, {"kind": "transcript", "ref": "986bed3c-0c09-43de-bb13-a65782b0cb7e:L363"}]
tags: ["pydantic", "validation"]
---

# Cross-field rules need a model validator

## Explanation

A field constraint sees only its own value, so it cannot check one field against another. `chosen` must match an option name, `upgrade_trigger` depends on `status`, and `ref`'s format depends on `kind`: each payload field can be valid alone while the model is not. Such rules go in a `@model_validator` that runs on the whole model.

## Why it came up

Step 1 pre-check: what rules 5-7 of the Decision spec have in common.

## Misconception

Guessed rules 5-7 share a dependency on provisional status or processing state; they share that each compares one field with another.
