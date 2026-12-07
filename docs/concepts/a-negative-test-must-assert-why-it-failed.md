---
title: "A negative test must assert why it failed"
kind: "concept"
category: "Testing"
part: "fundamentals"
importance: 8
rubric: {"usage": {"reason": "Only `pytest` runs it: 1 of 9.", "grade": 1}, "gap_cost": {"reason": "A rule's check breaks but its test still passes on an unrelated error; bad payloads are accepted until someone notices, then the test and rule are both fixed.", "grade": 2}, "centrality": {"reason": "Core of testing: a test can pass for the wrong reason, which reviewers of AI tests must catch.", "grade": 3}}
session_ids: ["601fbf50-9f56-497a-9cce-540b484246a6"]
sources: [{"kind": "transcript", "ref": "601fbf50-9f56-497a-9cce-540b484246a6:L90"}]
tags: ["pytest"]
---

# A negative test must assert why it failed

## Explanation

`pytest.raises(ValidationError)` accepts any validation error, so a case can pass for the wrong reason: if the good payload broke on another field, every negative case would still pass. Assert the failing field, such as `exc.value.errors()[0]["loc"]`, or the message with `match=`. Also show valid edge values pass (`superseded-by-0012`) and check the good payload round-trips.

## Why it came up

Review of `tests/test_models.py` against the Step 1 acceptance criteria.
