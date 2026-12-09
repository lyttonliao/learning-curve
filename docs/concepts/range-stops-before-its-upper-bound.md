---
title: "`range` stops before its upper bound"
kind: "debug"
category: "Python language"
part: "fundamentals"
importance: 1
rubric: {"usage": {"reason": "The test seeding helper: `pytest`, 1 of 9.", "grade": 1}, "gap_cost": {"reason": "Dev writes `range(1, 48)`; tests fail on the next run, fixed in one character.", "grade": 1}, "centrality": {"reason": "A footnote: AI gets it right unaided.", "grade": 0}, "level": {"reason": "range excludes its upper bound; beginner Python.", "grade": 0}}
session_ids: ["e695e8d2-658f-462a-aa15-2109d7e5a255"]
sources: [{"kind": "transcript", "ref": "e695e8d2-658f-462a-aa15-2109d7e5a255:L247-307"}]
tags: ["python", "off-by-one"]
---

# `range` stops before its upper bound

## Explanation

`range(1, 48)` yields 1 to 47. `seed_transcript` wrote 47 entries, so `CONCEPT_GOOD`'s ref `abc-123:L40-48` failed the marker check at L48, and all six notes tests built on it failed together. `range(1, 49)` writes lines 1 to 48.

## Why it came up

Six notes tests failed after the test seeding was moved into a helper.
