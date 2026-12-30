---
title: "A negative test must assert why it failed"
kind: "concept"
category: "Testing"
part: "fundamentals"
importance: 8
rubric: {"usage": {"reason": "Only `pytest` runs it: 1 of 17.", "grade": 1}, "gap_cost": {"reason": "A rule's check breaks but its test still passes on an unrelated error; bad payloads are accepted until someone notices, then the test and rule are both fixed.", "grade": 2}, "centrality": {"reason": "Core of testing: a test can pass for the wrong reason, which reviewers of AI tests must catch.", "grade": 3}, "level": {"reason": "A negative test must assert why it failed (spec anchor).", "grade": 1}}
session_ids: ["601fbf50-9f56-497a-9cce-540b484246a6", "4682a595-84cb-4f90-a56b-3b3f76b4ff1c", "9d1f23e0-66b4-4381-b83c-1a23d1541030"]
sources: [{"kind": "transcript", "ref": "601fbf50-9f56-497a-9cce-540b484246a6:L90"}, {"kind": "transcript", "ref": "4682a595-84cb-4f90-a56b-3b3f76b4ff1c:L547"}, {"kind": "transcript", "ref": "9d1f23e0-66b4-4381-b83c-1a23d1541030:L222"}, {"kind": "transcript", "ref": "9d1f23e0-66b4-4381-b83c-1a23d1541030:L227-241"}, {"kind": "code", "ref": "6c3f50b:tests/test_models.py:L265-268"}, {"kind": "code", "ref": "6c3f50b:tests/test_models.py:L123-124"}, {"kind": "code", "ref": "6c3f50b:tests/test_course.py:L88-96"}, {"kind": "code", "ref": "6c3f50b:tests/test_course.py:L222-238"}]
tags: ["pytest"]
---

# A negative test must assert why it failed

## Explanation

`pytest.raises(ValidationError)` accepts any validation error, so a case can pass for the wrong reason. Build each case as `{**GOOD, **patch}`, differing from a passing payload in one field, and assert that field's `loc` or the message with `match=`. Test the accept path too: with only rejection tests, a validator that rejects every ref still passes. An accept test needs no `assert`: it fails if validation raises.

## Why it came up

Writing the `Decision` and `Concept` rejection tests, then the digest-marker tests.
