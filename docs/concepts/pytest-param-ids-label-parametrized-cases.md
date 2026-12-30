---
title: "`pytest.param` ids label parametrized cases"
kind: "concept"
category: "Testing"
part: "tools"
importance: 1
rubric: {"usage": {"reason": "Only `pytest` runs it: 1 of 17.", "grade": 1}, "gap_cost": {"reason": "Cases without ids fail as `patch0-loc0-`, so the dev cannot tell which rule broke and reads each case by hand.", "grade": 1}, "centrality": {"reason": "A pytest labeling convenience.", "grade": 0}, "level": {"reason": "pytest.param ids label cases; mid-level pytest usage.", "grade": 1}}
session_ids: ["f75bdf11-09f0-4a05-a974-ea9414f29c3e"]
sources: [{"kind": "transcript", "ref": "f75bdf11-09f0-4a05-a974-ea9414f29c3e:L122-135"}, {"kind": "transcript", "ref": "f75bdf11-09f0-4a05-a974-ea9414f29c3e:L274-280"}, {"kind": "code", "ref": "6c3f50b:tests/test_models.py:L43-100"}]
tags: ["pytest"]
---

# `pytest.param` ids label parametrized cases

## Explanation

`@pytest.mark.parametrize(("patch", "loc", "msg"), [...])` runs the test once per case, filling those parameters in order; each run is its own test, so one failure hides no other. `pytest.param(..., id="2-blank-title")` names the case in output; `id=` is a keyword to `pytest.param`, not a fourth value. A bare tuple works but gets a generated id like `patch0-loc0-`.

## Why it came up

The dev asked why the cases had four arguments for three parameters.
