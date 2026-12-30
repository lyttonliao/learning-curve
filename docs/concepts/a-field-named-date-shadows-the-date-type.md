---
title: "A field named `date` shadows the `date` type"
kind: "concept"
category: "Python typing"
part: "fundamentals"
importance: 2
rubric: {"usage": {"reason": "`Decision.date` is parsed in `validate` and `adr`: 2 of 17.", "grade": 2}, "gap_cost": {"reason": "Dev adds a default to `date: date` and the class fails to define on import; fixed by importing the module.", "grade": 1}, "centrality": {"reason": "A naming gotcha mypy or a rerun surfaces.", "grade": 0}, "level": {"reason": "Name shadowing a type in a class body is a gotcha experience does not reliably teach.", "grade": 1}}
session_ids: ["986bed3c-0c09-43de-bb13-a65782b0cb7e"]
sources: [{"kind": "transcript", "ref": "986bed3c-0c09-43de-bb13-a65782b0cb7e:L330"}, {"kind": "code", "ref": "6c3f50b:learning_curve/models.py:L3"}, {"kind": "code", "ref": "6c3f50b:learning_curve/models.py:L113"}]
tags: ["typing"]
---

# A field named `date` shadows the `date` type

## Explanation

`date: date` passes mypy, but inside the class body the name `date` now refers to the field, so adding a default later (`date: date = ...`) breaks. Import the module instead: `import datetime as dt` and annotate `date: dt.date`.

## Why it came up

Review of the dev's first `Decision` model.
