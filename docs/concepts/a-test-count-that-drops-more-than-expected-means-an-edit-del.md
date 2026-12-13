---
title: "A test count that drops more than expected means an edit deleted tests"
kind: "debug"
category: "Testing"
part: "fundamentals"
importance: 4
rubric: {"usage": {"reason": "pytest: 1 of 9.", "grade": 1}, "gap_cost": {"reason": "Coverage silently shrinks; regressions in the lost tests ship until someone counts, then the tests are restored from git.", "grade": 2}, "centrality": {"reason": "A detail of checking a test edit.", "grade": 1}, "level": {"reason": "Comparing test counts to catch accidentally deleted tests is a mid-level habit.", "grade": 1}}
session_ids: ["962fc379-f047-46cc-9274-c97f33685019"]
sources: [{"kind": "transcript", "ref": "962fc379-f047-46cc-9274-c97f33685019:L1154-1183"}]
tags: ["pytest", "regression"]
---

# A test count that drops more than expected means an edit deleted tests

## Explanation

Deleting a 6-case test should have taken the suite from 153 to 147; the gate passed with 137. The edit had also cut every test after the deleted one, and a passing suite cannot show missing tests. Comparing the count against HEAD found the 10 extra losses, restored from git. After an edit that removes tests, check the count against the number you expect.

## Why it came up

Deleting the leverage bucket test during the centrality refactor.
