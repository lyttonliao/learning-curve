---
title: "Return validation errors as JSON so Claude can fix the field"
kind: "concept"
category: "Validating LLM output"
part: "project"
importance: 5
rubric: {"usage": {"reason": "`validate`, `adr` and `notes` print validation errors: 3 of 17.", "grade": 2}, "gap_cost": {"reason": "CLI prints `str(e)`; Claude gets prose, misreads which field failed and retries blindly; noticed in the retry loop and fixed in one line.", "grade": 1}, "centrality": {"reason": "Core of validating LLM output: errors are feedback the model can act on.", "grade": 3}, "level": {"reason": "Return structured validation errors so a client can fix the named field.", "grade": 1}}
session_ids: ["986bed3c-0c09-43de-bb13-a65782b0cb7e", "4c397b59-1599-4c59-a9a0-25bdc88630ac"]
sources: [{"kind": "transcript", "ref": "986bed3c-0c09-43de-bb13-a65782b0cb7e:L167"}, {"kind": "transcript", "ref": "986bed3c-0c09-43de-bb13-a65782b0cb7e:L239"}, {"kind": "transcript", "ref": "986bed3c-0c09-43de-bb13-a65782b0cb7e:L298"}, {"kind": "transcript", "ref": "4c397b59-1599-4c59-a9a0-25bdc88630ac:L188"}, {"kind": "transcript", "ref": "4c397b59-1599-4c59-a9a0-25bdc88630ac:L218"}, {"kind": "commit", "ref": "ad5859f"}, {"kind": "code", "ref": "6c3f50b:learning_curve/code.py:L203-215"}, {"kind": "code", "ref": "6c3f50b:learning_curve/code.py:L253-254"}, {"kind": "code", "ref": "6c3f50b:tests/test_code.py:L159-168"}, {"kind": "code", "ref": "6c3f50b:docs/decisions/0005-validation-errors-print-as-json-on-stdout.md:L13-17"}, {"kind": "code", "ref": "6c3f50b:learning_curve/errors.py:L6-13"}, {"kind": "code", "ref": "6c3f50b:learning_curve/validate.py:L49-52"}, {"kind": "code", "ref": "6c3f50b:learning_curve/cli.py:L15-20"}, {"kind": "code", "ref": "6c3f50b:learning_curve/cli.py:L32-38"}]
tags: ["pydantic", "llm"]
---

# Return validation errors as JSON so Claude can fix the field

## Explanation

The CLIs print `e.errors(include_url=False, include_context=False)` as JSON through `fail`, rather than `str(e)`. Each error carries a `loc` and message, so Claude, retrying a failed payload, can fix the named field. Model-validator errors have `loc` at the model level (`["source"]`), not the field; a `field_validator` reading `info.data` would give `["source", "ref"]`. Put the fix in the message: the category guard says `reuse 'Validating LLM output'`, so the first resend is right.

## Why it came up

Designing the `validate` CLI and the `source` model. Later, the category guard's error.
