---
title: "A union field's error `loc` names the failing branch"
kind: "concept"
category: "Validating LLM output"
part: "tools"
importance: 3
rubric: {"usage": {"reason": "`Decision.status` is validated by `validate`, `adr` and pytest: 3 of 17.", "grade": 2}, "gap_cost": {"reason": "An exact `loc` assertion fails on a correct rejection; seen at once, fixed by a prefix compare.", "grade": 1}, "centrality": {"reason": "A detail of reading Pydantic error locations.", "grade": 1}, "level": {"reason": "Union error shapes are a library detail experience does not reliably teach.", "grade": 1}}
session_ids: []
sources: [{"kind": "code", "ref": "6c3f50b:learning_curve/models.py:L18-20"}, {"kind": "code", "ref": "6c3f50b:tests/test_models.py:L100-105"}]
tags: ["pydantic"]
---

# A union field's error `loc` names the failing branch

## Explanation

`Status` is `Literal["provisional", "accepted"] | Annotated[str, Field(pattern=...)]`. Pydantic tries each branch and, when all fail, reports one error per branch with the branch label appended to the field's `loc`: `status: "done"` gives `("status", "literal['provisional','accepted']")` and `("status", "constrained-str")`. A test asserting `loc == ("status",)` fails on a correct rejection, so the tests compare `loc` as a prefix. A retrying LLM sees two errors for one field.

## Why it came up

`Decision.status` is such a union, and the bad-payload test's comment says it compares `loc` as a prefix because a union field appends the failing branch.
