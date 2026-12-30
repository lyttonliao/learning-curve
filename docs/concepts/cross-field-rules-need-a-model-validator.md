---
title: "Cross-field rules need a model validator"
kind: "concept"
category: "Validating LLM output"
part: "tools"
importance: 8
rubric: {"usage": {"reason": "`Decision` and `Source` validators run in `validate`, `adr`, `notes`, `code refs`, `code drift` and `course list` (through `read_front`): 6 of 17.", "grade": 2}, "gap_cost": {"reason": "Dev writes rule 6 one-directional, so a provisional decision without a trigger is accepted; caught by a parametrize case and fixed in the validator.", "grade": 2}, "centrality": {"reason": "Opens the section on rules that span fields.", "grade": 2}, "level": {"reason": "Cross-field rules need a model validator in Pydantic; mid-level validation.", "grade": 1}}
session_ids: ["986bed3c-0c09-43de-bb13-a65782b0cb7e", "e695e8d2-658f-462a-aa15-2109d7e5a255"]
sources: [{"kind": "transcript", "ref": "986bed3c-0c09-43de-bb13-a65782b0cb7e:L149-159"}, {"kind": "transcript", "ref": "986bed3c-0c09-43de-bb13-a65782b0cb7e:L363"}, {"kind": "transcript", "ref": "e695e8d2-658f-462a-aa15-2109d7e5a255:L155-178"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0003-one-model-validator-per-cross-field-rule.md:L13-17"}, {"kind": "code", "ref": "6c3f50b:learning_curve/models.py:L122-142"}, {"kind": "code", "ref": "6c3f50b:learning_curve/models.py:L195-205"}]
tags: ["pydantic", "validation"]
---

# Cross-field rules need a model validator

## Explanation

A field constraint sees only its own value, so it cannot check one field against another. `chosen` must match an option name, `upgrade_trigger` depends on `status`, and `ref`'s format depends on `kind`: each payload field can be valid alone while the model is not. Such rules go in a `@model_validator` that runs on the whole model. It belongs on the lowest model owning every field it reads: `check_refs_cite_own_sessions` reads `session_ids`, a sibling of `sources`, so it stays on `Concept`.

## Why it came up

Step 1 pre-check: what rules 5-7 of the Decision spec have in common. Later, a quiz on whether that check could move to `Source`.

## Misconception

Guessed rules 5-7 share a dependency on provisional status or processing state; they share that each compares one field with another.
